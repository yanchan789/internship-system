from django.contrib.auth import get_user_model
from rest_framework import serializers

from accounts.roles import get_role

from .models import InternshipRequest


class StudentSerializer(serializers.ModelSerializer):
    """Challenge A: the student shown inside each internship request."""
    role = serializers.SerializerMethodField()

    class Meta:
        model = get_user_model()
        fields = ['username', 'email', 'role']

    def get_role(self, obj):
        return get_role(obj)


class InternshipRequestSerializer(serializers.ModelSerializer):
    student = StudentSerializer(read_only=True)
    student_username = serializers.ReadOnlyField(source='student.username')

    class Meta:
        model = InternshipRequest
        fields = ['id', 'student', 'student_username', 'company_name', 'position',
                  'start_date', 'end_date', 'status', 'created_at']
        read_only_fields = ['id', 'status', 'created_at']
