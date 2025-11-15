from rest_framework import serializers
from .models import DashboardWidget

class DashboardWidgetSerializer(serializers.ModelSerializer):
    class Meta:
        model = DashboardWidget
        fields = ['widget_id', 'widget_type', 'x', 'y', 'width', 'height', 'config', 'data_source']
