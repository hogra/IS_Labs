from django import forms
from .models import Employee, Automobile, Driver, Waybill

class EmployeeForm(forms.ModelForm):
    class Meta:
        model = Employee
        fields = ['fullname']
        widgets = {
            'fullname': forms.TextInput(attrs={
                'class': 'w-full bg-slate-50 border border-slate-200 rounded-lg p-2.5 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500',
                'placeholder': 'Иванов Иван Иванович'
            })
        }

class AutomobileForm(forms.ModelForm):
    class Meta:
        model = Automobile
        fields = ['brand', 'license_plate', 'year', 'fuel_rate']
        widgets = {
            'brand': forms.TextInput(attrs={
                'class': 'w-full bg-slate-50 border border-slate-200 rounded-lg p-2.5 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500',
                'placeholder': 'Toyota Camry'
            }),
            'license_plate': forms.TextInput(attrs={
                'class': 'w-full bg-slate-50 border border-slate-200 rounded-lg p-2.5 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500',
                'placeholder': 'А111АА 77'
            }),
            'year': forms.NumberInput(attrs={
                'class': 'w-full bg-slate-50 border border-slate-200 rounded-lg p-2.5 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500',
                'placeholder': '2022'
            }),
            'fuel_rate': forms.NumberInput(attrs={
                'class': 'w-full bg-slate-50 border border-slate-200 rounded-lg p-2.5 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500',
                'step': '0.001',
                'placeholder': '0.080'
            })
        }

class DriverForm(forms.ModelForm):
    class Meta:
        model = Driver
        fields = ['employee', 'automobile']
        widgets = {
            'employee': forms.Select(attrs={
                'class': 'w-full bg-slate-50 border border-slate-200 rounded-lg p-2.5 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500'
            }),
            'automobile': forms.Select(attrs={
                'class': 'w-full bg-slate-50 border border-slate-200 rounded-lg p-2.5 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500'
            })
        }

class WaybillForm(forms.ModelForm):
    class Meta:
        model = Waybill
        fields = ['driver', 'departure_time', 'arrival_time', 'initial_mileage', 'final_mileage']
        widgets = {
            'driver': forms.Select(attrs={
                'id': 'form-driver-select',
                'class': 'w-full bg-slate-50 border border-slate-200 rounded-lg p-2.5 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500'
            }),
            'departure_time': forms.DateTimeInput(attrs={
                'type': 'datetime-local',
                'class': 'w-full bg-slate-50 border border-slate-200 rounded-lg p-2.5 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500'
            }),
            'arrival_time': forms.DateTimeInput(attrs={
                'type': 'datetime-local',
                'class': 'w-full bg-slate-50 border border-slate-200 rounded-lg p-2.5 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500'
            }),
            'initial_mileage': forms.NumberInput(attrs={
                'id': 'form-initial-mileage',
                'step': '0.1',
                'class': 'w-full bg-slate-50 border border-slate-200 rounded-lg p-2.5 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500',
                'placeholder': '0.0'
            }),
            'final_mileage': forms.NumberInput(attrs={
                'id': 'form-final-mileage',
                'step': '0.1',
                'class': 'w-full bg-slate-50 border border-slate-200 rounded-lg p-2.5 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500',
                'placeholder': '0.0'
            })
        }