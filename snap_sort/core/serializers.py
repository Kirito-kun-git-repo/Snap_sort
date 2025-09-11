from rest_framework import serializers

class UserRegistrationSerializer(serializers.Serializer):
    username = serializers.CharField(max_length=150)
    password = serializers.CharField(write_only=True)
    profile_photo = serializers.ImageField()

class AdminEventUploadSerializer(serializers.Serializer):
    event_name = serializers.CharField(max_length=255)
    photos = serializers.ListField(
        child=serializers.ImageField(), 
        allow_empty=False
    )