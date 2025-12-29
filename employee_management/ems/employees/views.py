from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, permission_required
from django.core.paginator import Paginator
from django.db.models import Q
from .models import Employee
from .forms import EmployeeForm 
from django.db.models import Sum, Avg
import csv
from django.http import HttpResponse



@login_required
def dashboard(request):
    total_employees = Employee.objects.count()
    total_salary = Employee.objects.aggregate(Sum('salary'))['salary__sum'] or 0
    avg_salary = Employee.objects.aggregate(Avg('salary'))['salary__avg'] or 0

    return render(request, 'dashboard.html', {
        'total_employees': total_employees,
        'total_salary': total_salary,
        'avg_salary': round(avg_salary, 2)
    })


# 🔹 READ (List Employees)
@login_required
@permission_required('employees.view_employee', raise_exception=True)
def employee_list(request):
    query = request.GET.get('q', '')

    employees = Employee.objects.all()

    if query:
        employees = employees.filter(
            Q(name__icontains=query) |
            Q(email__icontains=query) |
            Q(position__icontains=query)
        )

    paginator = Paginator(employees, 5)  # 5 employees per page
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    return render(request, 'employee_list.html', {
        'page_obj': page_obj,
        'query': query
    })

@login_required
@permission_required('employees.view_employee', raise_exception=True)
def export_employees_csv(request):
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="employees.csv"'

    writer = csv.writer(response)
    writer.writerow(['Name', 'Email', 'Position', 'Salary'])

    for emp in Employee.objects.all():
        writer.writerow([emp.name, emp.email, emp.position, emp.salary])

    return response



# 🔹 CREATE (Add Employee)
@login_required
@permission_required('employees.add_employee', raise_exception=True)
def employee_create(request):
    if request.method == 'POST':
        form = EmployeeForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('employee_list')
    else:
        form = EmployeeForm()

    return render(request, 'employee_form.html', {
        'form': form
    })


# 🔹 UPDATE (Edit Employee)
@login_required
@permission_required('employees.change_employee', raise_exception=True)
def employee_update(request, pk):
    employee = get_object_or_404(Employee, pk=pk)

    if request.method == 'POST':
        form = EmployeeForm(request.POST, instance=employee)
        if form.is_valid():
            form.save()
            return redirect('employee_list')
    else:
        form = EmployeeForm(instance=employee)

    return render(request, 'employee_form.html', {
        'form': form
    })


# 🔹 DELETE (Delete Employee)
@login_required
@permission_required('employees.delete_employee', raise_exception=True)
def employee_delete(request, pk):
    employee = get_object_or_404(Employee, pk=pk)

    if request.method == 'POST':
        employee.delete()
        return redirect('employee_list')

    return render(request, 'employee_confirm_delete.html', {
        'employee': employee
    })
