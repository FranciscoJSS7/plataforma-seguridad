"""Publica eventos inventados por MQTT, como lo haría el agente de un edificio."""

import json
import random
import time
import uuid

import paho.mqtt.client as mqtt
from django.conf import settings
from django.core.management.base import BaseCommand
from django.utils import timezone

# (sistema, tipo, gravedad, descripción, dispositivo)
EJEMPLOS = [
    ("acceso", "acceso_concedido", 0, "Huella válida, puerta principal", "zk-uca-01"),
    ("acceso", "acceso_concedido", 0, "Tarjeta válida, estacionamiento", "zk-uca-02"),
    ("acceso", "acceso_denegado", 1, "Tarjeta no registrada", "zk-uca-01"),
    ("acceso", "puerta_forzada", 2, "Apertura sin autorización, acceso norte", "zk-uca-03"),
    ("acceso", "puerta_abierta_mucho_tiempo", 1, "Puerta de servicio abierta más de 60 s", "zk-uca-04"),
    ("incendio", "alarma_incendio", 2, "Detector de humo piso 3", "edwards-fx1000"),
    ("incendio", "falla", 1, "Falla de lazo 2", "edwards-fx1000"),
]


class Command(BaseCommand):
    help = "Publica eventos simulados en edificios/<edificio>/eventos."

    def add_arguments(self, parser):
        parser.add_argument("--edificio", default="demo")
        parser.add_argument("--cantidad", type=int, default=0, help="0 = sin fin")
        parser.add_argument("--intervalo", type=float, default=2.0, help="Segundos entre eventos")

    def handle(self, *args, **options):
        cliente = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id=f"simulador-{uuid.uuid4().hex[:8]}")
        cliente.connect(settings.MQTT_HOST, settings.MQTT_PORT)
        cliente.loop_start()
        topico = f"edificios/{options['edificio']}/eventos"
        enviados = 0
        try:
            while options["cantidad"] == 0 or enviados < options["cantidad"]:
                sistema, tipo, gravedad, descripcion, dispositivo = random.choice(EJEMPLOS)
                mensaje = {
                    "id": str(uuid.uuid4()),
                    "edificio": options["edificio"],
                    "dispositivo": dispositivo,
                    "sistema": sistema,
                    "tipo": tipo,
                    "gravedad": gravedad,
                    "descripcion": descripcion,
                    "ocurrido_en": timezone.now().isoformat(),
                    "datos": {"simulado": True},
                }
                cliente.publish(topico, json.dumps(mensaje), qos=1).wait_for_publish()
                enviados += 1
                self.stdout.write(f"{topico} ← {tipo}")
                time.sleep(options["intervalo"])
        except KeyboardInterrupt:
            pass
        finally:
            cliente.loop_stop()
            cliente.disconnect()
        self.stdout.write(self.style.SUCCESS(f"{enviados} eventos publicados"))
