"""Envía a la nube lo que está en la cola, en orden, y lo borra solo cuando llega."""

import logging

import paho.mqtt.client as mqtt

logger = logging.getLogger(__name__)


class Publicador:
    def __init__(self, cola, edificio, host, port, cliente=None, espera_confirmacion=5):
        self.cola = cola
        self.topico = f"edificios/{edificio}/eventos"
        self.espera_confirmacion = espera_confirmacion
        self.cliente = cliente or mqtt.Client(
            mqtt.CallbackAPIVersion.VERSION2, client_id=f"agente-{edificio}"
        )
        self.host = host
        self.port = port

    def conectar(self):
        # paho reconecta solo; entre intentos espera de 1 a 30 segundos.
        self.cliente.reconnect_delay_set(min_delay=1, max_delay=30)
        self.cliente.connect_async(self.host, self.port)
        self.cliente.loop_start()

    def desconectar(self):
        self.cliente.loop_stop()
        self.cliente.disconnect()

    def enviar_pendientes(self):
        """Envía lo pendiente. Devuelve cuántos eventos confirmó el broker."""
        if not self.cliente.is_connected():
            return 0
        enviados = 0
        for id_evento, mensaje in self.cola.pendientes():
            try:
                info = self.cliente.publish(self.topico, mensaje, qos=1)
                info.wait_for_publish(timeout=self.espera_confirmacion)
            except (RuntimeError, ValueError) as error:
                logger.warning("No se pudo enviar %s: %s", id_evento, error)
                break
            if not info.is_published():
                # Sin confirmación se corta aquí para no desordenar los eventos.
                break
            self.cola.confirmar(id_evento)
            enviados += 1
        return enviados
