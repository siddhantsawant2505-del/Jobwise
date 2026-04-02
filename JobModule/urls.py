from django.urls import path
from . import views
from django.contrib.auth.views import LogoutView

urlpatterns = [
    path('',views.home,name='Home'),
    path("login/", views.login_view, name="login"),
    path("register/", views.register_view, name="register"),
    path("logout/", LogoutView.as_view(next_page="login"), name="logout"),
    path('dashboard/', views.dashboard_view, name='dashboard'),
    path('upload/', views.resume_upload_view, name='resume_upload'),
    path('cover-letter/', views.generate_cover_letter_view, name='cover_letter'),
]
