"""
URL configuration for apexlab project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include
from f1_analytics.api import api
from f1_analytics import views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/', api.urls),
    path('', views.index, name='index'),
    path('new-analysis/', views.new_analysis, name='new_analysis'),
    path('analysis/<int:analysis_id>/', views.analysis_detail, name='analysis_detail'),
    path('login/', views.login_view, name='login'),
    path('register/', views.register_view, name='register'),
    path('logout/', views.logout_view, name='logout'),
]
