# maintenance_project/urls.py

from django.contrib import admin
from django.urls import path, include
from django.contrib.auth import views as auth_views

urlpatterns = [
    path('admin/', admin.site.urls),

    path('login/', auth_views.LoginView.as_view(template_name='inventory/login.html'), name='login'),
    
    # --- UPDATE THIS LINE ---
    # Tell LogoutView to show our new template after logging out.
    path('logout/', auth_views.LogoutView.as_view(template_name='inventory/logged_out.html'), name='logout'),

    path('', include('inventory.urls')),
]