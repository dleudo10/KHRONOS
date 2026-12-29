from rest_framework import serializers

class WorkflowSummaryKpisSerializer(serializers.Serializer):
    total_workflows = serializers.IntegerField()
    active_workflows = serializers.IntegerField()
    inactive_workflows = serializers.IntegerField()
    pending_versions = serializers.IntegerField()