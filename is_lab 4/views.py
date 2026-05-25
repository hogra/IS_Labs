from django.shortcuts import render, redirect, get_object_or_404  # Исправлено: было get_object_
from django.http import HttpResponseForbidden
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from models import Employee


def get_user_role(user):
    # Определяет роль пользователя
    if not user.is_authenticated:
        return 'guest'
    return user.username


def index(request):
    # Главная страница со списком сотрудников
    role = get_user_role(request.user)
    employees = Employee.objects.all()

    context = {
        'employees': employees,
        'role': role
    }
    return render(request, 'index.html', context)


def user_login(request):
    # Страница авторизации
    error = None
    if request.method == 'POST':
        u = request.POST.get('username')
        p = request.POST.get('password')
        user = authenticate(username=u, password=p)
        if user:
            login(request, user)
            return redirect('index')
        error = "Неверные учетные данные"
    return render(request, 'login.html', {'error': error})


def user_logout(request):
    logout(request)
    return redirect('index')


@login_required
def save_employee(request):
    role = get_user_role(request.user)
    if role not in ['director', 'deputy']:
        return HttpResponseForbidden("У вас нет прав на сохранение")

    if request.method == 'POST':
        emp_id = request.POST.get('id')
        data = {
            'last_name': request.POST.get('last_name'),
            'first_name': request.POST.get('first_name'),
            'position': request.POST.get('position'),
            'address': request.POST.get('address'),
            'personal_phone': request.POST.get('personal_phone'),
            'work_phone': request.POST.get('work_phone'),
        }

        if emp_id:
            Employee.objects.filter(id=emp_id).update(**data)
        else:
            if role != 'director':
                return HttpResponseForbidden("Только директор может добавлять новых сотрудников")
            Employee.objects.create(**data)

    return redirect('index')


@login_required
def delete_employee(request, pk):
    role = get_user_role(request.user)
    if role != 'director':
        return HttpResponseForbidden("Только директор может удалять записи")

    if request.method == 'POST':
        emp = get_object_or_404(Employee, pk=pk)
        emp.delete()

    return redirect('index')