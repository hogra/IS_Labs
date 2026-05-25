from django import forms

class DateForm(forms.Form):
    target_date = forms.DateField(
        label="На дату",
        widget=forms.DateInput(attrs={'type': 'date', 'class': 'form-control'})
    )

class PeriodForm(forms.Form):
    start_date = forms.DateField(
        label="С даты",
        widget=forms.DateInput(attrs={'type': 'date', 'class': 'form-control'})
    )
    end_date = forms.DateField(
        label="По дату",
        widget=forms.DateInput(attrs={'type': 'date', 'class': 'form-control'})
    )