from django.contrib import admin
from django.urls import path

from eventos.views import api_eventos, consola

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/eventos/", api_eventos, name="api-eventos"),
    path("", consola, name="consola"),
]
