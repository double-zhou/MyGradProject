from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from core import views

urlpatterns = [
    # 后台管理系统 (仅限教师/管理员)
    path('admin/', admin.site.urls),

    # 启用 Django 标准认证系统 (用于学生登录)
    # 这会启用 /accounts/login/ 和 /accounts/logout/
    path('accounts/', include('django.contrib.auth.urls')),

    path('core/', include('core.urls')),

    # 首页
    path('', views.index, name='index'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)