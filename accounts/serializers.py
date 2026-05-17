from rest_framework import serializers
from .models import User

class UserRegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=4)
    matric_number = serializers.CharField(required=False, allow_null=True, allow_blank=True)
    department = serializers.CharField(required=False, allow_null=True, allow_blank=True)

    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'password', 'full_name', 'role', 'matric_number', 'department']

    def create(self, validated_data):
        # Clean out conditional fields if the user is a Lecturer
        if validated_data.get('role') == 'LECTURER':
            validated_data['matric_number'] = None
            validated_data['department'] = None
            
        # Safely create the user instance with hashed passwords
        user = User.objects.create_user(
            username=validated_data['username'],
            email=validated_data['email'],
            password=validated_data['password'],
            full_name=validated_data['full_name'],
            role=validated_data['role'],
            matric_number=validated_data.get('matric_number'),
            department=validated_data.get('department')
        )
        return user