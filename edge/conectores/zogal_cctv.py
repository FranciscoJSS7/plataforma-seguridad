"""Conector de CCTV: lee las alertas de supervisión de ZOGAL CCTV (la app de video de Sebita).

ZOGAL corre en el mismo PC del edificio y revisa NVR y cámaras Uniview (en línea, discos,
grabación, reloj, retención). Este conector consulta su API cada cierto tiempo y convierte
cada alerta en un evento de la plataforma. Solo lee: nunca cambia nada en ZOGAL ni en los equipos.

Depende únicamente de GET /api/health/alerts?days=N, que devuelve las alertas abiertas y
cerradas del período: id, key, device_id, severity ('bad'|'warn'|'info'), message,
ts_start, ts_end (None si sigue abierta).
"""

import json
import logging
import re
import uuid
from datetime import datetime, timezone
from urllib.error import URLError
from urllib.request import urlopen

from nucleo.conector import Conector
from nucleo.evento import Evento

logger = logging.getLogger("agente.zogal")

GRAVEDAD = {"bad": 2, "warn": 1, "info": 0}

# Último tramo de la clave de la alerta de ZOGAL (dev3:ch2:offline, dev3:disk1, ...) -> tipo de evento
TIPOS = [
    (re.compile(r":ch\d+:offline$"), "camara_sin_conexion"),
    (re.compile(r":offline$"), "equipo_fuera_de_linea"),
    (re.compile(r":unknown$"), "revision_fallida"),
    (re.compile(r":disk\w+$"), "falla_disco"),
    (re.compile(r":nodisk$"), "sin_discos"),
    (re.compile(r":rec\d+$"), "camara_no_graba"),
    (re.compile(r":clock$"), "reloj_desfasado"),
    (re.compile(r":retention$"), "retencion_baja"),
]

# Espacio fijo para que la misma alerta genere siempre el mismo id de evento:
# si el agente se reinicia y la vuelve a enviar, la nube no la duplica.
ESPACIO_IDS = uuid.UUID("6f1d2c3e-5a4b-4c8d-9e0f-7a6b5c4d3e2f")


def tipo_de(clave):
    for patron, tipo in TIPOS:
        if patron.search(clave):
            return tipo
    return "alerta_cctv"


def hora_iso(segundos):
    return datetime.fromtimestamp(segundos, timezone.utc).isoformat()


def eventos_de_alerta(alerta, origen):
    """Una alerta abierta da un evento; si ya se cerró, da además el evento de resolución."""
    tipo = tipo_de(alerta["key"])
    dispositivo = f"zogal-{alerta['device_id']}" if alerta.get("device_id") is not None else "zogal"
    datos = {"origen": "zogal-cctv", "alerta_id": alerta["id"], "clave": alerta["key"]}
    eventos = [
        Evento(
            id=str(uuid.uuid5(ESPACIO_IDS, f"{origen}|{alerta['id']}|abierta")),
            sistema="cctv",
            tipo=tipo,
            gravedad=GRAVEDAD.get(alerta.get("severity"), 1),
            descripcion=alerta["message"],
            dispositivo=dispositivo,
            ocurrido_en=hora_iso(alerta["ts_start"]),
            datos=datos,
        )
    ]
    if alerta.get("ts_end"):
        eventos.append(
            Evento(
                id=str(uuid.uuid5(ESPACIO_IDS, f"{origen}|{alerta['id']}|cerrada")),
                sistema="cctv",
                tipo=f"{tipo}_resuelto",
                gravedad=0,
                descripcion=f"Resuelto: {alerta['message']}",
                dispositivo=dispositivo,
                ocurrido_en=hora_iso(alerta["ts_end"]),
                datos=datos,
            )
        )
    return eventos


def obtener_json(url, timeout=10):
    with urlopen(url, timeout=timeout) as respuesta:
        return json.loads(respuesta.read().decode("utf-8"))


class ZogalCCTV(Conector):
    nombre = "zogal"

    def __init__(self, url="http://127.0.0.1:8080", intervalo=60.0, dias=2, obtener=obtener_json):
        self.url = url.rstrip("/")
        self.intervalo = intervalo
        self.dias = dias
        self.obtener = obtener
        self.enviados = set()          # ids de eventos ya emitidos en esta ejecución
        self.disponible = None         # None = aún no se sabe

    def revisar(self, emitir):
        """Una consulta a ZOGAL. Emite solo lo que no se haya emitido antes."""
        try:
            alertas = self.obtener(f"{self.url}/api/health/alerts?days={self.dias}")
        except (URLError, OSError, ValueError) as error:
            if self.disponible is not False:
                logger.warning("ZOGAL CCTV no responde en %s: %s", self.url, error)
                emitir(Evento(sistema="cctv", tipo="servicio_video_sin_respuesta", gravedad=1,
                              descripcion="La app de video (ZOGAL CCTV) no responde", dispositivo="zogal"))
            self.disponible = False
            return
        if self.disponible is False:
            emitir(Evento(sistema="cctv", tipo="servicio_video_sin_respuesta_resuelto", gravedad=0,
                          descripcion="La app de video (ZOGAL CCTV) volvió a responder", dispositivo="zogal"))
        self.disponible = True
        # De la más antigua a la más reciente, para que lleguen en orden.
        for alerta in sorted(alertas, key=lambda a: a["ts_start"]):
            for evento in eventos_de_alerta(alerta, self.url):
                if evento.id not in self.enviados:
                    self.enviados.add(evento.id)
                    emitir(evento)

    def ejecutar(self, emitir, detener):
        while not detener.is_set():
            self.revisar(emitir)
            detener.wait(self.intervalo)
