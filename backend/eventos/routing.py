from django.urls import path

from .consumers import ConsolaConsumer

websocket_urlpatterns = [path("ws/consola/", ConsolaConsumer.as_asgi())]
