from django.contrib import admin
from django.urls import path
from django.contrib.auth import views as auth_views
from attendance import views

urlpatterns = [
    path('admin/', admin.site.urls),
    
    # Auth
    path('signup/', views.signup_view, name='signup'),
    path('login/', auth_views.LoginView.as_view(template_name='login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),

    # Main Dashboard (Routes to specific dashboard based on role)
    path('', views.dashboard_view, name='dashboard'),

    # Actions
    path('course/add/', views.add_course, name='add_course'),
    path('course/join/<int:course_id>/', views.join_course, name='join_course'),
    path('enrollment/approve/<int:id>/', views.approve_enrollment, name='approve_enrollment'),
    path('attendance/mark/<int:course_id>/', views.mark_attendance, name='mark_attendance'),
]