from django.contrib import admin
from django.urls import path

from eventos.views import consola

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", consola, name="consola"),
]
