from django.urls import path
from . import views

app_name = "core"

urlpatterns = [
    # 课程详情页
    path("course/<int:course_id>/", views.course_detail, name="course_detail"),
    # 代码运行 API
    path("api/run_code/", views.run_code, name="run_code"),
    # AI 助手 API
    path("api/ai_chat/", views.ai_chat, name="ai_chat"),
    # 区块链 API
    path("api/connect_wallet/", views.connect_wallet, name="connect_wallet"),
    path("api/wallet_info/", views.wallet_info, name="wallet_info"),
    path(
        "api/mint_certificate/", views.mint_course_certificate, name="mint_certificate"
    ),
]
