from django.shortcuts import render

from .models import Evento


def consola(request):
    eventos = Evento.objects.select_related("edificio", "dispositivo")[:50]
    return render(request, "eventos/consola.html", {"eventos": [e.como_dict() for e in eventos]})
