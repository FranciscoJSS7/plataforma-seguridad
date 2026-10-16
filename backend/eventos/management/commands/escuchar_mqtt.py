"""Worker: escucha a los agentes por MQTT y guarda los eventos."""

import logging

import paho.mqtt.client as mqtt
from django.conf import settings
from django.core.management.base import BaseCommand
from django.db import close_old_connections

from eventos.procesamiento import MensajeInvalido, procesar_mensaje

logger = logging.getLogger(__name__)


class Command(BaseCommand):
    help = "Escucha edificios/+/eventos y guarda cada evento."

    def handle(self, *args, **options):
        # Sesión persistente: si el worker se reinicia, el broker le guarda los
        # eventos que lleguen mientras tanto y se los entrega al volver.
        cliente = mqtt.Client(
            mqtt.CallbackAPIVersion.VERSION2, client_id="plataforma-worker", clean_session=False
        )
        cliente.on_connect = self.al_conectar
        cliente.on_message = self.al_recibir
        cliente.connect(settings.MQTT_HOST, settings.MQTT_PORT)
        self.stdout.write(f"Escuchando {settings.MQTT_TOPICO_EVENTOS} en {settings.MQTT_HOST}:{settings.MQTT_PORT}")
        try:
            cliente.loop_forever()
        except KeyboardInterrupt:
            cliente.disconnect()

    def al_conectar(self, cliente, userdata, flags, reason_code, properties):
        # Se suscribe en cada conexión para recuperar la suscripción tras un corte.
        cliente.subscribe(settings.MQTT_TOPICO_EVENTOS, qos=1)

    def al_recibir(self, cliente, userdata, mensaje):
        close_old_connections()
        try:
            evento, creado = procesar_mensaje(mensaje.payload)
        except MensajeInvalido as error:
            self.stderr.write(f"Mensaje descartado en {mensaje.topic}: {error}")
            return
        except Exception:
            logger.exception("Error guardando mensaje de %s", mensaje.topic)
            return
        if creado:
            self.stdout.write(f"Guardado {evento.tipo} de {evento.edificio.codigo}")
