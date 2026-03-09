"""
Django settings for edusmart project.
"""

import os
from pathlib import Path

# Build paths inside the project like this: BASE_DIR / 'subdir'.
BASE_DIR = Path(__file__).resolve().parent.parent

# SECURITY WARNING: keep the secret key used in production secret!
SECRET_KEY = "django-insecure-grad-project-demo-key"

# SECURITY WARNING: don't run with debug turned on in production!
DEBUG = True

ALLOWED_HOSTS = []

# Application definition

INSTALLED_APPS = [
    "jazzmin",  # Admin 美化 (必须在 django.contrib.admin 之前)
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "core.apps.CoreConfig",  # 注册核心应用
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "edusmart.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],  # 指向模板目录
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.debug",
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

WSGI_APPLICATION = "edusmart.wsgi.application"

# Database
# 导师注意：这里配置了 MySQL，请确保本地 MySQL 服务已启动且创建了 edusmart_db 数据库
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.mysql",
        "NAME": "edusmart_db",
        "USER": "root",  # 请根据您本地环境修改
        "PASSWORD": "123456",  # 请根据您本地环境修改
        "HOST": "127.0.0.1",
        "PORT": "3306",
        "OPTIONS": {
            "init_command": "SET sql_mode='STRICT_TRANS_TABLES'",
        },
    }
}

# User Model
AUTH_USER_MODEL = "core.User"

# Password validation
AUTH_PASSWORD_VALIDATORS = [
    {
        "NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"
    },
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
]

# Internationalization
LANGUAGE_CODE = "zh-hans"
TIME_ZONE = "Asia/Shanghai"
USE_I18N = True
USE_TZ = True

# Static files (CSS, JavaScript, Images)
STATIC_URL = "static/"
STATICFILES_DIRS = [BASE_DIR / "static"]

# Media files (User uploads)
MEDIA_URL = "media/"
MEDIA_ROOT = BASE_DIR / "media"

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# 登录成功后跳转到首页
LOGIN_REDIRECT_URL = "/"
# 退出成功后跳转到首页
LOGOUT_REDIRECT_URL = "/"

### 总结

# AI 助手配置 (DeepSeek API)
# 请在 https://platform.deepseek.com 获取 API Key
DEEPSEEK_API_KEY = "sk-2f0d6eb374024e1a9d3bc172048273c9"  # 请填入你的 API Key
DEEPSEEK_API_URL = "https://api.deepseek.com/v1/chat/completions"

# ========================
# 区块链配置 (Sepolia 测试网)
# ========================
BLOCKCHAIN_RPC_URL = "https://sepolia.infura.io/v3/YOUR_INFURA_KEY"  # 请替换为你的 Infura/Alchemy RPC URL
BLOCKCHAIN_SIGNER_PRIVATE_KEY = ""  # 后端签名用私钥 (与部署合约的钱包相同)

# 合约地址 (已部署到 Sepolia)
EDU_TOKEN_ADDRESS = "0x06030958373Bc49c62Ccbc3196F29FE46b3e3559"
EDU_CERTIFICATE_ADDRESS = "0xF8baC99F8343D10eD55bA7BF22016Eb08D2b2553"

# ABI 文件路径
EDU_TOKEN_ABI_PATH = BASE_DIR / "core" / "EduToken_ABI.json"
EDU_CERTIFICATE_ABI_PATH = BASE_DIR / "core" / "EduCertificate_ABI.json"

# Jazzmin 后台 UI 配置
JAZZMIN_SETTINGS = {
    "site_title": "EduSmart 后台管理",
    "site_header": "智学云 EduSmart",
    "site_brand": "EduSmart Admin",
    "welcome_sign": "欢迎使用智学云管理后台",
    "copyright": "EduSmart 智学云",
    "search_model": "core.User",
    "show_ui_builder": True,
}
