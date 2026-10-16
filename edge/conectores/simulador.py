"""Conector de prueba: inventa eventos de acceso e incendio."""

import random

from nucleo.conector import Conector
from nucleo.evento import Evento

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


class Simulador(Conector):
    nombre = "simulador"

    def __init__(self, intervalo=2.0):
        self.intervalo = intervalo

    def ejecutar(self, emitir, detener):
        while not detener.wait(self.intervalo):
            sistema, tipo, gravedad, descripcion, dispositivo = random.choice(EJEMPLOS)
            emitir(
                Evento(
                    sistema=sistema,
                    tipo=tipo,
                    gravedad=gravedad,
                    descripcion=descripcion,
                    dispositivo=dispositivo,
                    datos={"simulado": True},
                )
            )
