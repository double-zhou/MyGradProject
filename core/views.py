import json
import subprocess
import random
import requests
from django.shortcuts import render, get_object_or_404, redirect
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth.decorators import login_required
from django.conf import settings
from .models import (
    Course,
    KnowledgeNode,
    CodeSubmission,
    User,
    AIChatMessage,
    LearningRecord,
)
from .web3_auth import (
    generate_nonce,
    verify_wallet_signature,
    generate_reward_signature,
    get_token_balance,
    mint_certificate,
)


# --- 新增：首页视图 ---
def index(request):
    """
    学生端首页：
    - 未登录：展示欢迎页 (Landing Page)
    - 已登录：展示推荐课程和学习仪表盘
    """
    context = {}

    if request.user.is_authenticated:
        # 1. 获取推荐课程 (这里简单取前3个，实际可用之前的算法)
        context["recommended_courses"] = Course.objects.all().order_by("-created_at")[
            :3
        ]

        # 2. 获取用户的最近学习记录 (如果有 LearningRecord 表可关联查询)
        # 这里仅做示例
        context["user_role"] = request.user.get_role_display()
    else:
        # 未登录展示热门课程作为吸引
        context["demo_courses"] = Course.objects.all()[:4]

    return render(request, "index.html", context)


# --- 原有的功能保持不变 ---


def mock_recommendation_algorithm(user, current_course):
    tags = current_course.tags.split(",")
    related = Course.objects.filter(tags__icontains=tags[0]).exclude(
        id=current_course.id
    )[:3]
    return related


def course_detail(request, course_id):
    course = get_object_or_404(Course, id=course_id)
    lessons = course.lessons.all()

    nodes = course.knowledge_nodes.all()
    echarts_data = {"nodes": [], "links": [], "categories": [{"name": "知识点"}]}

    for i, node in enumerate(nodes):
        symbol_size = node.importance * 15
        echarts_data["nodes"].append(
            {
                "id": str(node.id),
                "name": node.name,
                "symbolSize": symbol_size,
                "category": 0,
                "draggable": True,
                "value": node.importance,
            }
        )

    for node in nodes:
        for prev in node.previous_nodes.all():
            echarts_data["links"].append(
                {"source": str(prev.id), "target": str(node.id)}
            )

    recommendations = mock_recommendation_algorithm(request.user, course)

    context = {
        "course": course,
        "lessons": lessons,
        "graph_data": json.dumps(echarts_data),
        "recommendations": recommendations,
    }
    return render(request, "course_detail.html", context)


@csrf_exempt
@login_required
def run_code(request):
    if request.method == "POST":
        code = request.POST.get("code", "")
        try:
            result = subprocess.run(
                ["python", "-c", code], capture_output=True, text=True, timeout=2
            )
            output = result.stdout if result.returncode == 0 else result.stderr
            status = "Accepted" if result.returncode == 0 else "Error"
        except Exception as e:
            output = str(e)
            status = "System Error"

        CodeSubmission.objects.create(
            user=request.user, code_content=code, result=status, output_log=output
        )

        response_data = {"output": output, "status": status}

        # 区块链：如果代码运行成功且用户已绑定钱包，生成代币奖励凭证
        if (
            status == "Accepted"
            and hasattr(request.user, "wallet_address")
            and request.user.wallet_address
        ):
            try:
                submission = CodeSubmission.objects.filter(
                    user=request.user, code_content=code, result=status
                ).latest("created_at")
                reward_nonce = submission.id  # 使用提交 ID 作为 nonce
                reward_amount = 10 * (10**18)  # 10 EDU (18 decimals)
                signature = generate_reward_signature(
                    request.user.wallet_address, reward_amount, reward_nonce
                )
                submission.reward_nonce = reward_nonce
                submission.save()
                response_data["reward"] = {
                    "amount": "10",
                    "nonce": reward_nonce,
                    "signature": signature,
                    "token_address": settings.EDU_TOKEN_ADDRESS,
                }
            except Exception as e:
                response_data["reward_error"] = str(e)

        return JsonResponse(response_data)
    return JsonResponse({"error": "Method not allowed"}, status=405)


def call_deepseek_api(user_message, code_context=""):
    """调用 DeepSeek API 获取 AI 回复"""
    api_key = getattr(settings, "DEEPSEEK_API_KEY", "")
    api_url = getattr(
        settings, "DEEPSEEK_API_URL", "https://api.deepseek.com/v1/chat/completions"
    )

    if not api_key:
        return "⚠️ AI 服务未配置，请联系管理员设置 API Key。"

    # 构建系统提示
    system_prompt = """你是一个专业的编程助手，帮助学生解决编程问题。
请用简洁清晰的中文回答。如果学生提供了代码，请分析代码并给出具体建议。
回答要有教育意义，不仅解决问题，还要帮助学生理解原理。"""

    # 构建用户消息
    if code_context:
        full_message = (
            f"我的代码：\n```python\n{code_context}\n```\n\n我的问题：{user_message}"
        )
    else:
        full_message = user_message

    try:
        response = requests.post(
            api_url,
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
            },
            json={
                "model": "deepseek-chat",
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": full_message},
                ],
                "temperature": 0.7,
                "max_tokens": 1000,
            },
            timeout=30,
        )

        if response.status_code == 200:
            data = response.json()
            return data["choices"][0]["message"]["content"]
        else:
            return f"⚠️ AI 服务暂时不可用 (错误码: {response.status_code})"
    except requests.exceptions.Timeout:
        return "⚠️ AI 响应超时，请稍后重试。"
    except Exception as e:
        return f"⚠️ 请求失败: {str(e)}"


@csrf_exempt
@login_required
def ai_chat(request):
    """AI 编程助手 API"""
    if request.method == "POST":
        user_message = request.POST.get("message", "").strip()
        code_context = request.POST.get("code", "").strip()
        course_id = request.POST.get("course_id")

        if not user_message:
            return JsonResponse({"error": "请输入问题"}, status=400)

        # 调用 DeepSeek API
        ai_response = call_deepseek_api(user_message, code_context)

        # 保存对话记录
        try:
            AIChatMessage.objects.create(
                user=request.user,
                course_id=course_id if course_id else None,
                user_message=user_message,
                ai_response=ai_response,
                code_context=code_context,
            )
        except Exception:
            pass  # 保存失败不影响返回结果

        return JsonResponse({"response": ai_response})
    return JsonResponse({"error": "Method not allowed"}, status=405)


# ========================
# 区块链相关视图
# ========================


@csrf_exempt
@login_required
def connect_wallet(request):
    """用户绑定 MetaMask 钱包"""
    if request.method == "GET":
        # 返回一个 nonce 给前端签名
        nonce = generate_nonce()
        request.user.nonce = nonce
        request.user.save(update_fields=["nonce"])
        return JsonResponse(
            {"nonce": nonce, "message": f"EduSmart Login Nonce: {nonce}"}
        )

    if request.method == "POST":
        wallet_address = request.POST.get("wallet_address", "").strip()
        signature = request.POST.get("signature", "").strip()

        if not wallet_address or not signature:
            return JsonResponse({"error": "缺少参数"}, status=400)

        # 验证签名
        if verify_wallet_signature(wallet_address, signature, request.user.nonce):
            # 检查该钱包是否已被其他用户绑定
            existing = (
                User.objects.filter(wallet_address__iexact=wallet_address)
                .exclude(id=request.user.id)
                .first()
            )
            if existing:
                return JsonResponse({"error": "该钱包已被其他账号绑定"}, status=400)

            request.user.wallet_address = wallet_address
            request.user.nonce = ""  # 清空 nonce 防止重放
            request.user.save(update_fields=["wallet_address", "nonce"])
            return JsonResponse({"success": True, "wallet_address": wallet_address})
        else:
            return JsonResponse({"error": "签名验证失败"}, status=400)

    return JsonResponse({"error": "Method not allowed"}, status=405)


@login_required
def wallet_info(request):
    """获取当前用户的钱包信息和代币余额"""
    wallet = request.user.wallet_address
    if not wallet:
        return JsonResponse({"connected": False})

    try:
        balance = str(get_token_balance(wallet))
    except Exception:
        balance = "0"

    return JsonResponse(
        {
            "connected": True,
            "wallet_address": wallet,
            "edu_balance": balance,
            "token_address": settings.EDU_TOKEN_ADDRESS,
            "cert_address": settings.EDU_CERTIFICATE_ADDRESS,
        }
    )


@csrf_exempt
@login_required
def mint_course_certificate(request):
    """铸造结业证书 (SBT)"""
    if request.method != "POST":
        return JsonResponse({"error": "Method not allowed"}, status=405)

    course_id = request.POST.get("course_id")
    wallet = request.user.wallet_address

    if not wallet:
        return JsonResponse({"error": "未绑定钱包，无法领取证书"}, status=400)

    try:
        course = Course.objects.get(id=course_id)
        # 获取学习记录，这里简化的业务逻辑为：只要申请领证，就发放
        record, _ = LearningRecord.objects.get_or_create(
            user=request.user, course=course
        )

        if record.mint_tx_hash:
            return JsonResponse({"error": "您已领取过该课程的证书"}, status=400)

        # 构建元数据 URI (可优化为储存在 IPFS)
        token_uri = (
            f"https://edusmart.com/api/cert/metadata/{course.id}/{request.user.id}"
        )

        # 调用智能合约进行铸造
        tx_hash = mint_certificate(wallet, course.id, token_uri)

        # 保存交易哈希
        record.mint_tx_hash = tx_hash
        record.save()

        return JsonResponse(
            {"success": True, "tx_hash": tx_hash, "message": "证书发放交易已上链"}
        )
    except Exception as e:
        return JsonResponse({"error": str(e)}, status=500)
