"""Convierte un mensaje MQTT del agente en un Evento y lo avisa a la consola.

El formato del mensaje está en docs/formato-evento.md. El backend nunca conoce
marcas: solo este formato común.
"""

import json
import logging

from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer
from django.utils.dateparse import parse_datetime

from dispositivos.models import Dispositivo, Sistema
from edificios.models import Edificio

from .models import Evento, Gravedad

logger = logging.getLogger(__name__)

GRUPO_CONSOLA = "consola"
CAMPOS_OBLIGATORIOS = ("id", "edificio", "sistema", "tipo", "ocurrido_en")


class MensajeInvalido(ValueError):
    pass


def procesar_mensaje(payload):
    """Guarda el evento y lo envía a la consola. Devuelve (evento, creado)."""
    try:
        mensaje = json.loads(payload)
    except (TypeError, ValueError) as error:
        raise MensajeInvalido(f"JSON inválido: {error}") from error

    faltantes = [campo for campo in CAMPOS_OBLIGATORIOS if not mensaje.get(campo)]
    if faltantes:
        raise MensajeInvalido(f"Faltan campos: {', '.join(faltantes)}")
    if mensaje["sistema"] not in Sistema.values:
        raise MensajeInvalido(f"Sistema desconocido: {mensaje['sistema']}")
    if mensaje.get("gravedad", 0) not in Gravedad.values:
        raise MensajeInvalido(f"Gravedad desconocida: {mensaje['gravedad']}")
    ocurrido_en = parse_datetime(mensaje["ocurrido_en"])
    if ocurrido_en is None or ocurrido_en.tzinfo is None:
        raise MensajeInvalido("ocurrido_en debe ser fecha ISO 8601 con zona horaria")

    try:
        edificio = Edificio.objects.get(codigo=mensaje["edificio"])
    except Edificio.DoesNotExist as error:
        raise MensajeInvalido(f"Edificio no registrado: {mensaje['edificio']}") from error

    dispositivo = None
    if mensaje.get("dispositivo"):
        # Un equipo nuevo se registra solo; después se completa en el admin.
        dispositivo, _ = Dispositivo.objects.get_or_create(
            edificio=edificio,
            codigo=mensaje["dispositivo"],
            defaults={"sistema": mensaje["sistema"]},
        )

    evento, creado = Evento.objects.get_or_create(
        id=mensaje["id"],
        defaults={
            "edificio": edificio,
            "dispositivo": dispositivo,
            "sistema": mensaje["sistema"],
            "tipo": mensaje["tipo"],
            "gravedad": mensaje.get("gravedad", 0),
            "descripcion": mensaje.get("descripcion", ""),
            "ocurrido_en": ocurrido_en,
            "datos": mensaje.get("datos", {}),
        },
    )
    if creado:
        avisar_consola(evento)
    else:
        logger.info("Evento %s repetido, se ignora", evento.id)
    return evento, creado


def avisar_consola(evento):
    channel_layer = get_channel_layer()
    async_to_sync(channel_layer.group_send)(
        GRUPO_CONSOLA, {"type": "evento.nuevo", "evento": evento.como_dict()}
    )
