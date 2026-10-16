from django.contrib import admin

from .models import Dispositivo


@admin.register(Dispositivo)
class DispositivoAdmin(admin.ModelAdmin):
    list_display = ("codigo", "nombre", "sistema", "marca", "edificio")
    list_filter = ("sistema", "edificio")
