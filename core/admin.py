from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User, Course, KnowledgeNode, Lesson, CodeSubmission, LearningRecord

# --- 1. 自定义用户管理 (关键修改) ---
class CustomUserAdmin(UserAdmin):
    # 在原有字段集的基础上，追加我们的自定义字段
    fieldsets = UserAdmin.fieldsets + (
        ('扩展信息 (必填)', {'fields': ('role',)}),
        ('个人资料', {'fields': ('avatar', 'bio')}),
    )
    # 在列表页也能看到角色
    list_display = ('username', 'email', 'role', 'is_staff')
    list_filter = ('role', 'is_staff', 'is_superuser')

# 注册 User 模型时使用我们要自定义的配置
admin.site.register(User, CustomUserAdmin)


# --- 2. 课程相关的内联管理 ---
class LessonInline(admin.StackedInline):
    model = Lesson
    extra = 1

class KnowledgeNodeInline(admin.StackedInline):
    model = KnowledgeNode
    extra = 1
    fk_name = 'course'

@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ('title', 'instructor', 'created_at')
    search_fields = ('title',)
    list_filter = ('tags',) # 增加标签筛选
    inlines = [LessonInline, KnowledgeNodeInline] # 在课程页直接添加章节和知识点

@admin.register(KnowledgeNode)
class KnowledgeNodeAdmin(admin.ModelAdmin):
    list_display = ('name', 'course', 'importance')
    filter_horizontal = ('previous_nodes',) # 优化多选框样式

@admin.register(CodeSubmission)
class CodeSubmissionAdmin(admin.ModelAdmin):
    list_display = ('user', 'language', 'result', 'created_at')
    list_filter = ('result', 'language')

@admin.register(LearningRecord)
class LearningRecordAdmin(admin.ModelAdmin):
    # 修复：去掉了 'progress_percent'，因为模型中未定义该字段
    list_display = ('user', 'course', 'rating')