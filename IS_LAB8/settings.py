import os

# Определение базовой директории проекта
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Основные настройки безопасности для локальной разработки
DEBUG = True
SECRET_KEY = "django-secure-separated-multi-file-app-key-sqlite"
ROOT_URLCONF = "urls"

# Настройка локальной базы данных SQLite
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": os.path.join(BASE_DIR, "db.sqlite3"),
    }
}

# Список подключенных приложений
INSTALLED_APPS = [
    "django.contrib.contenttypes",
    "django.contrib.auth",
    "django.contrib.staticfiles",
    "reports",  # Регистрируем наше приложение отчетов, чтобы у моделей был app_label
]

# Набор промежуточного ПО (Middleware)
MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

# Настройка рендеринга HTML-шаблонов
TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [os.path.join(BASE_DIR, "templates")],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.debug",
                "django.template.context_processors.request",
            ],
        },
    }
]

# Конфигурация статических файлов (CSS, JS)
STATIC_URL = "/static/"
STATICFILES_DIRS = [
    os.path.join(BASE_DIR, "static"),
]