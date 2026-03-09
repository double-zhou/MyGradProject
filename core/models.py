from django.db import models
from django.contrib.auth.models import AbstractUser
from django.core.validators import MinValueValidator, MaxValueValidator


# 1. 用户模型扩展
class User(AbstractUser):
    ROLE_CHOICES = (
        ("student", "学生"),
        ("teacher", "教师"),
        ("admin", "管理员"),
    )
    role = models.CharField(
        max_length=10, choices=ROLE_CHOICES, default="student", verbose_name="角色"
    )
    avatar = models.ImageField(
        upload_to="avatars/", null=True, blank=True, verbose_name="头像"
    )
    bio = models.TextField(blank=True, verbose_name="个人简介")
    # 区块链相关字段
    wallet_address = models.CharField(
        max_length=42, blank=True, null=True, unique=True, verbose_name="钱包地址"
    )
    nonce = models.CharField(
        max_length=32, blank=True, default="", verbose_name="签名随机数"
    )

    class Meta:
        verbose_name = "用户"
        verbose_name_plural = verbose_name

    def save(self, *args, **kwargs):
        if self.is_superuser:
            self.is_staff = True
            self.role = "admin"
        else:
            if self.role in ["teacher", "admin"]:
                self.is_staff = True
            else:
                self.is_staff = False
        super().save(*args, **kwargs)


# 2. 课程模型
class Course(models.Model):
    title = models.CharField(max_length=200, verbose_name="课程标题")
    instructor = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        limit_choices_to={"role": "teacher"},
        verbose_name="讲师",
    )
    description = models.TextField(verbose_name="课程描述")
    cover_image = models.ImageField(
        upload_to="courses/", verbose_name="封面图", null=True, blank=True
    )
    created_at = models.DateTimeField(auto_now_add=True)
    tags = models.CharField(
        max_length=200, help_text="逗号分隔，如: Python,Web", verbose_name="标签"
    )

    def __str__(self):
        return self.title

    class Meta:
        verbose_name = "课程"
        verbose_name_plural = verbose_name


# 3. 知识图谱节点
class KnowledgeNode(models.Model):
    course = models.ForeignKey(
        Course, on_delete=models.CASCADE, related_name="knowledge_nodes"
    )
    name = models.CharField(max_length=100, verbose_name="知识点名称")
    previous_nodes = models.ManyToManyField(
        "self", blank=True, symmetrical=False, verbose_name="前置知识点"
    )
    importance = models.IntegerField(
        default=1,
        validators=[MinValueValidator(1), MaxValueValidator(5)],
        verbose_name="重要度(1-5)",
    )

    def __str__(self):
        return f"{self.course.title}-{self.name}"

    class Meta:
        verbose_name = "知识点节点"
        verbose_name_plural = verbose_name


# 4. 章节 (修改了这里)
class Lesson(models.Model):
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name="lessons")
    title = models.CharField(max_length=200)

    # --- 修改开始 ---
    # 新增：允许上传本地视频文件
    video_file = models.FileField(
        upload_to="videos/", verbose_name="上传视频文件", blank=True, null=True
    )
    # 保留：外部链接作为备选 (如果没有上传文件，就用这个链接)
    video_url = models.URLField(
        verbose_name="外部视频链接",
        blank=True,
        null=True,
        help_text="如果上传了文件，将优先播放文件",
    )
    # --- 修改结束 ---

    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order"]
        verbose_name = "章节"
        verbose_name_plural = verbose_name


# 5. 代码提交记录
class CodeSubmission(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    code_content = models.TextField(verbose_name="代码内容")
    language = models.CharField(max_length=20, default="python")
    result = models.CharField(max_length=20, default="Pending")
    output_log = models.TextField(blank=True, null=True, verbose_name="运行输出")
    created_at = models.DateTimeField(auto_now_add=True)
    # 区块链：代币奖励领取凭证
    reward_claimed = models.BooleanField(default=False, verbose_name="已领取代币奖励")
    reward_nonce = models.IntegerField(
        null=True, blank=True, verbose_name="奖励领取Nonce"
    )

    class Meta:
        verbose_name = "代码提交"
        verbose_name_plural = verbose_name


class LearningRecord(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    course = models.ForeignKey(Course, on_delete=models.CASCADE)
    rating = models.IntegerField(null=True, blank=True)
    viewed_at = models.DateTimeField(auto_now=True)
    # 区块链：NFT 结业证书
    nft_token_id = models.IntegerField(
        null=True, blank=True, verbose_name="NFT Token ID"
    )
    mint_tx_hash = models.CharField(
        max_length=66, blank=True, null=True, verbose_name="铸造交易哈希"
    )


# 7. AI 助手对话记录
class AIChatMessage(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    course = models.ForeignKey(Course, on_delete=models.CASCADE, null=True, blank=True)
    user_message = models.TextField(verbose_name="用户消息")
    ai_response = models.TextField(verbose_name="AI回复")
    code_context = models.TextField(blank=True, verbose_name="代码上下文")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "AI对话记录"
        verbose_name_plural = verbose_name
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.user.username} - {self.created_at.strftime('%Y-%m-%d %H:%M')}"
