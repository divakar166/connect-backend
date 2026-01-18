from django.urls import path
from . import views

urlpatterns = [
    # Developer endpoints
    path('developer/register/', views.developer_register, name='developer-register'),
    path('developer/login/', views.developer_login, name='developer-login'),
    path('developer/verify-token/', views.verify_token, name='developer-verify'),
    
    # Recruiter endpoints
    path('recruiter/register/', views.recruiter_register, name='recruiter-register'),
    path('recruiter/login/', views.recruiter_login, name='recruiter-login'),
    path('recruiter/verify-token/', views.verify_token, name='recruiter-verify'),
]
