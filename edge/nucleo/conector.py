"""Interfaz que cumple cada conector de marca (ZKTeco, Edwards, etc.)."""

import threading


class Conector:
    nombre = "base"

    def ejecutar(self, emitir, detener: threading.Event):
        """Lee el equipo hasta que `detener` se active.

        Por cada evento llama a `emitir(evento)` con un nucleo.evento.Evento.
        Si el equipo se desconecta, el conector reintenta solo; nunca debe
        controlar el equipo ni participar en abrir puertas.
        """
        raise NotImplementedError
