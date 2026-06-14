# config/urls.py
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path('admin/', admin.site.urls),
    
    # HTML-страницы
    path('', include('core.urls')),
    
    # API v1
    path('api/v1/', include('api.v1.urls')),
]