from django.contrib import admin

from .models import Cliente, Edificio

admin.site.register(Cliente)


@admin.register(Edificio)
class EdificioAdmin(admin.ModelAdmin):
    list_display = ("nombre", "codigo", "cliente")
