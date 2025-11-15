from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from .models import Config, UserProfile, Attendance, Task, DataSource
from django.contrib.auth.models import User
from django.views.decorators.http import require_POST
import json
from django.core.serializers import serialize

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

    data_sources = DataSource.objects.filter(user=request.user)
    data_sources_json = serialize('json', data_sources, fields=('name',))


    context = {
        'config': config,
        'users': User.objects.all(),
        'data_sources': data_sources,
        'data_sources_json': data_sources_json,
    }
    return render(request, 'dashboard.html', context)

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
    return render(request, 'dashboard.html', context)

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

@login_required
def upload_csv(request):
    if not request.user.is_superuser:
        return redirect('home_view')

    if request.method == 'POST':
        # Simple validation
        if 'csv_file' in request.FILES and 'source_name' in request.POST:
            source_name = request.POST['source_name']
            csv_file = request.FILES['csv_file']

            # Create a new DataSource object
            DataSource.objects.create(
                user=request.user,
                name=source_name,
                source_type='csv',
                file=csv_file
            )
    
    return redirect('admin_dashboard')


# API Views
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from .serializers import DashboardWidgetSerializer
from .models import DashboardWidget

class DashboardWidgetAPI(APIView):
    """
    API for managing dashboard widgets.
    """
    permission_classes = [IsAuthenticated]

    def get(self, request):
        """
        Return a list of all dashboard widgets for the current user.
        """
        widgets = DashboardWidget.objects.filter(user=request.user)
        serializer = DashboardWidgetSerializer(widgets, many=True)
        return Response(serializer.data)

    def post(self, request):
        """
        Batch create/update dashboard widgets.
        The request data should be a list of widget objects.
        """
        widget_data_list = request.data
        if not isinstance(widget_data_list, list):
            return Response({"error": "Request data must be a list of widget objects."}, status=status.HTTP_400_BAD_REQUEST)

        # Delete all existing widgets for this user to handle deletions.
        # A more sophisticated approach might handle updates individually, but this is simpler for a full layout save.
        DashboardWidget.objects.filter(user=request.user).delete()

        serializer = DashboardWidgetSerializer(data=widget_data_list, many=True)
        if serializer.is_valid():
            # Add the user to each widget instance before saving
            for widget_data in serializer.validated_data:
                DashboardWidget.objects.create(user=request.user, **widget_data)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@login_required
def profile_view(request):
    config = Config.objects.first()
    if not config:
        config = Config.objects.create()

    user_profile, created = UserProfile.objects.get_or_create(user=request.user)

    context = {
        'config': config,
        'user_profile': user_profile,
    }
    return render(request, 'profile.html', context)



@login_required
def tables_view(request):
    return render(request, 'tables.html')

@login_required
def billing_view(request):
    return render(request, 'billing.html')

