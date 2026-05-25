import os
import sys
import django
from django.conf import settings
from django.core.management import execute_from_command_line
from django.apps import AppConfig
from pathlib import Path



BASE_DIR = Path(__file__).resolve().parent
sys.path.append(str(BASE_DIR))

# Виртуальная конфигурация приложения.
class EmployeesAppConfig(AppConfig):
    name = 'main'
    label = 'employees_app'
    verbose_name = 'Управление персоналом'

    def ready(self):
        # чтобы модели зарегистрировались в реестре Django
        try:
            import models
        except ImportError:
            pass

if not settings.configured:
    settings.configure(
        DEBUG=True,
        SECRET_KEY='temporary-secret-key-12345',
        DATABASES={
            'default': {
                'ENGINE': 'django.db.backends.sqlite3',
                'NAME': BASE_DIR / 'db.sqlite3',
            }
        },
        INSTALLED_APPS=[
            'django.contrib.auth',
            'django.contrib.contenttypes',
            'django.contrib.sessions',
            'django.contrib.messages',
            'django.contrib.staticfiles',
            'main.EmployeesAppConfig',
        ],
        STATIC_URL='/static/',
        STATICFILES_DIRS=[BASE_DIR],
        MIDDLEWARE=[
            'django.middleware.security.SecurityMiddleware',
            'django.contrib.sessions.middleware.SessionMiddleware',
            'django.middleware.common.CommonMiddleware',
            'django.middleware.csrf.CsrfViewMiddleware',
            'django.contrib.auth.middleware.AuthenticationMiddleware',
            'django.contrib.messages.middleware.MessageMiddleware',
        ],
        ROOT_URLCONF='urls',
        TEMPLATES=[{
            'BACKEND': 'django.template.backends.django.DjangoTemplates',
            'DIRS': [BASE_DIR / 'templates'],
            'APP_DIRS': True,
            'OPTIONS': {
                'context_processors': [
                    'django.template.context_processors.debug',
                    'django.template.context_processors.request',
                    'django.contrib.auth.context_processors.auth',
                    'django.contrib.messages.context_processors.messages',
                ],
            },
        }],
    )
    django.setup()
def init_system():
    # Проверка RUN_MAIN предотвращает двойной запуск при autoreload
    if os.environ.get('RUN_MAIN') == 'true':
        return

    from django.core.management import call_command
    from django.db import connection

    # для системных таблиц
    call_command('migrate', interactive=False)

    # Schema Editor
    from models import Employee
    with connection.schema_editor() as schema_editor:
        table_name = Employee._meta.db_table
        if table_name not in connection.introspection.table_names():
            print(f"Создание таблицы {table_name}...")
            schema_editor.create_model(Employee)

    from django.contrib.auth.models import User
    users_to_create = [
        ('director', '123', True),
        ('deputy', '123', False),
        ('secretary', '123', False),
    ]

    for username, password, is_admin in users_to_create:
        if not User.objects.filter(username=username).exists():
            if is_admin:
                User.objects.create_superuser(username, '', password)
            else:
                User.objects.create_user(username, '', password)
            print(f"Пользователь '{username}' готов.")


if __name__ == "__main__":
    init_system()
    if len(sys.argv) == 1:
        sys.argv.append('runserver')
    execute_from_command_line(sys.argv)