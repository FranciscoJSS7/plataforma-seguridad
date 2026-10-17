from django.http import JsonResponse
from django.shortcuts import render

from .models import Evento


def ultimos_eventos():
    return [e.como_dict() for e in Evento.objects.select_related("edificio", "dispositivo")[:50]]


def consola(request):
    return render(request, "eventos/consola.html", {"eventos": ultimos_eventos()})


def api_eventos(request):
    return JsonResponse(ultimos_eventos(), safe=False)
