import os
import uuid
import requests
import cloudinary.uploader
from dotenv import load_dotenv
from django.shortcuts import render
from rest_framework import status, permissions
from rest_framework.views import APIView
from rest_framework.response import Response
from .serializers import UserRegistrationSerializer, AdminEventUploadSerializer
from .models import User, Event

load_dotenv()


# -------------------------
# Utility functions
# -------------------------

def upload_to_cloudinary(file):
    """Uploads file to Cloudinary and returns the secure URL."""
    try:
        result = cloudinary.uploader.upload(file)
        return result.get('secure_url')
    except Exception as e:
        raise RuntimeError(f"Cloudinary upload failed: {str(e)}")


def create_user(username, password, photo_url, is_admin=False):
    """Creates and saves a user in the DB."""
    try:
        user = User(username=username, profile_photo_url=photo_url, is_admin=is_admin)
        user.set_password(password)
        user.save()
        return user
    except Exception as e:
        raise RuntimeError(f"Database save failed: {str(e)}")


def send_to_ai_model(user_id, image_url, role="user"):
    """Sends user data to the AI model endpoint (if configured)."""
    ai_model_url = os.getenv("AI_MODEL_URL")
    if not ai_model_url:
        return

    payload = {
        "user_id": str(user_id),
        "image_url": image_url,
        "role": role
    }
    try:
        response = requests.post(ai_model_url, json=payload, timeout=10)
        if response.status_code != 200:
            print(f"AI model returned error: {response.text}")
    except requests.RequestException as e:
        print(f"Failed to send data to AI model: {e}")


# -------------------------
# Views
# -------------------------

class RegisterUserView(APIView):
    def post(self, request):
        serializer = UserRegistrationSerializer(data=request.data)
        if serializer.is_valid():
            username = serializer.validated_data['username']
            password = serializer.validated_data['password']
            profile_photo = serializer.validated_data['profile_photo']

            try:
                photo_url = upload_to_cloudinary(profile_photo)
                user = create_user(username, password, photo_url, is_admin=False)
                send_to_ai_model(user.user_id, photo_url, role="user")
            except RuntimeError as e:
                return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

            return Response({
                "message": "User registered successfully",
                "user_id": user.user_id,
                "profile_photo_url": photo_url
            }, status=status.HTTP_201_CREATED)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class RegisterAdminView(APIView):
    def post(self, request):
        serializer = UserRegistrationSerializer(data=request.data)
        if serializer.is_valid():
            username = serializer.validated_data['username']
            password = serializer.validated_data['password']
            profile_photo = serializer.validated_data['profile_photo']

            try:
                photo_url = upload_to_cloudinary(profile_photo)
                admin_user = create_user(username, password, photo_url, is_admin=True)
                send_to_ai_model(admin_user.user_id, photo_url, role="admin")
            except RuntimeError as e:
                return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

            return Response({
                "message": "Admin registered successfully",
                "admin_id": admin_user.user_id,
                "profile_photo_url": photo_url
            }, status=status.HTTP_201_CREATED)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class AdminEventUploadView(APIView):
    permission_classes = [permissions.IsAdminUser]

    def post(self, request):
        serializer = AdminEventUploadSerializer(data=request.data)
        if serializer.is_valid():
            event_name = serializer.validated_data['event_name']
            photos = serializer.validated_data['photos']

            # Find or create event
            event = Event.objects(event_name=event_name).first()
            if not event:
                event = Event(event_name=event_name, photos=[])

            for photo in photos:
                try:
                    photo_url = upload_to_cloudinary(photo)
                    event.photos.append({
                        "photo_id": str(uuid.uuid4()),
                        "photo_url": photo_url
                    })
                except RuntimeError as e:
                    return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

            event.save()

            return Response({
                "message": f"Uploaded {len(photos)} photos to event '{event_name}'",
                "event_id": str(event.id),
                "photos": event.photos
            }, status=status.HTTP_201_CREATED)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


# -------------------------
# Template pages
# -------------------------

def register_page(request):
    return render(request, 'register.html')


def register_admin_page(request):
    return render(request, 'register_admin.html')
