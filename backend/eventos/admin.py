from django.contrib import admin

from .models import Evento


@admin.register(Evento)
class EventoAdmin(admin.ModelAdmin):
    list_display = ("ocurrido_en", "edificio", "sistema", "tipo", "gravedad", "dispositivo")
    list_filter = ("sistema", "gravedad", "edificio")
    search_fields = ("tipo", "descripcion")
