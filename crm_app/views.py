from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from .models import Config, UserProfile, Attendance, Task
from django.contrib.auth.models import User
from django.views.decorators.http import require_POST

# Home View - redirects to appropriate dashboard based on user role
@login_required
def home_view(request):
    if request.user.is_superuser: # Assuming superuser is Admin for now
        return redirect('admin_dashboard')
    else:
        return redirect('employee_dashboard')

# Admin Dashboard View
@login_required
def admin_dashboard(request):
    if not request.user.is_superuser:
        return redirect('home_view') # Or show an access denied page

    config = Config.objects.first() # Get the single global config
    if not config:
        config = Config.objects.create() # Create if it doesn't exist

    context = {
        'config': config,
        'users': User.objects.all(),
        # Add more context for admin features later
    }
    return render(request, 'crm_app/admin_dashboard.html', context)

# Employee Dashboard View
@login_required
def employee_dashboard(request):
    # For now, assuming non-superuser is an employee
    # Later, we'll use UserProfile.jobField
    config = Config.objects.first()
    if not config:
        config = Config.objects.create() # Create if it doesn't exist

    context = {
        'config': config,
        'user_profile': UserProfile.objects.get_or_create(user=request.user)[0],
        # Add more context for employee features later
    }
    return render(request, 'crm_app/employee_dashboard.html', context)

@login_required
@require_POST
def update_config(request):
    if not request.user.is_superuser:
        return redirect('home_view') # Access denied

    config = Config.objects.first()
    if not config:
        config = Config.objects.create()

    config.attendanceEnabled = 'attendanceEnabled' in request.POST
    config.salaryModuleEnabled = 'salaryModuleEnabled' in request.POST
    config.taskModuleEnabled = 'taskModuleEnabled' in request.POST
    config.learningCenterMode = 'learningCenterMode' in request.POST
    config.darkMode = 'darkMode' in request.POST
    config.appTitle = request.POST.get('appTitle', config.appTitle)
    config.save()

    return redirect('admin_dashboard')
