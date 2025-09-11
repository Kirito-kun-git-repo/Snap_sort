from django.urls import path
from .views import RegisterUserView
from .views import RegisterUserView, register_page
from .views import AdminEventUploadView
from . import views



urlpatterns = [
    path('register/', RegisterUserView.as_view(), name='register'),
    path('register-admin/', views.register_admin_page, name='register-admin'),  # Admin form
    path('register-page/', register_page, name='register_page'),
    path('admin/upload-event/', AdminEventUploadView.as_view(), name='admin-upload-event'),
]

