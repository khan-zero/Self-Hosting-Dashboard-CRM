from django.db import models
from django.contrib.auth.models import User # Django's built-in User model

class Config(models.Model):
    # Dynamic Configuration Module - replacing Firestore document
    attendanceEnabled = models.BooleanField(default=True)
    salaryModuleEnabled = models.BooleanField(default=True)
    taskModuleEnabled = models.BooleanField(default=True)
    learningCenterMode = models.BooleanField(default=False)
    darkMode = models.BooleanField(default=False) # Global theme preference
    appTitle = models.CharField(max_length=255, default="Dynamic Enterprise Suite")

    def __str__(self):
        return "Global Configuration"

    class Meta:
        verbose_name = "Global Configuration"
        verbose_name_plural = "Global Configurations"

class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    jobField = models.CharField(max_length=100, blank=True, null=True) # e.g., Marketing, Development
    public_user_id = models.CharField(max_length=50, unique=True, blank=True, null=True) # Mandatory for collaboration/lookups

    def __str__(self):
        return self.user.username

class Attendance(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    clockIn = models.DateTimeField()
    clockOut = models.DateTimeField(null=True, blank=True)
    date = models.DateField() # YYYY-MM-DD string from blueprint, but DateField is better

    def __str__(self):
        return f"{self.user.username} - {self.date}"

class Task(models.Model):
    title = models.CharField(max_length=255)
    jobField = models.CharField(max_length=100) # Critical for filtering
    status_choices = [
        ('To Do', 'To Do'),
        ('In Progress', 'In Progress'),
        ('Done', 'Done'),
    ]
    status = models.CharField(max_length=20, choices=status_choices, default='To Do')
    assignedTo = models.ForeignKey(User, on_delete=models.CASCADE, related_name='assigned_tasks')

    def __str__(self):
        return self.title

# Create your models here.

class DataSource(models.Model):
    """
    Represents a data source connected by a user, e.g., an uploaded CSV file.
    """
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='data_sources')
    name = models.CharField(max_length=100)
    source_type = models.CharField(max_length=50, default='csv') # e.g., 'csv', 'google_analytics'
    file = models.FileField(upload_to='user_uploads/', blank=True, null=True) # Path relative to MEDIA_ROOT
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} ({self.source_type}) - {self.user.username}"

class DashboardWidget(models.Model):
    """
    Stores the configuration and layout for a single widget on a user's dashboard.
    """
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='dashboard_widgets')
    widget_id = models.CharField(max_length=100) # A unique ID for the widget on the frontend
    widget_type = models.CharField(max_length=50, default='kpi') # e.g., 'kpi', 'chart', 'table'
    
    # Gridstack.js properties
    x = models.IntegerField(default=0)
    y = models.IntegerField(default=0)
    width = models.IntegerField(default=2)
    height = models.IntegerField(default=1)

    # Widget-specific configuration
    config = models.JSONField(default=dict, blank=True)
    data_source = models.ForeignKey(DataSource, on_delete=models.SET_NULL, null=True, blank=True)

    class Meta:
        unique_together = ('user', 'widget_id') # Each user has a unique set of widget IDs
        ordering = ['y', 'x'] # Order widgets by their position on the grid

    def __str__(self):
        return f"{self.user.username} - {self.widget_id} ({self.widget_type})"
