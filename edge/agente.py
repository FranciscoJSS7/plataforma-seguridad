"""Agente del edificio: lee los equipos y envía los eventos a la nube.

Uso (desde la carpeta edge/):
    python agente.py --edificio demo
"""

import argparse
import logging
import threading
import time

from conectores.simulador import Simulador
from conectores.zogal_cctv import ZogalCCTV
from nucleo.cola import Cola
from nucleo.publicador import Publicador

logger = logging.getLogger("agente")

# Cada conector se arma con los argumentos de la línea de comandos.
CONECTORES = {
    "simulador": lambda argumentos: Simulador(),
    "zogal": lambda argumentos: ZogalCCTV(argumentos.zogal_url),
}


def leer_argumentos():
    parser = argparse.ArgumentParser(description="Agente del edificio")
    parser.add_argument("--edificio", default="demo", help="Código del edificio en la plataforma")
    parser.add_argument("--mqtt-host", default="localhost")
    parser.add_argument("--mqtt-port", type=int, default=1883)
    parser.add_argument("--cola", default="cola.sqlite3", help="Archivo de la cola local")
    parser.add_argument("--conector", action="append", choices=sorted(CONECTORES), help="Se puede repetir")
    parser.add_argument("--zogal-url", default="http://127.0.0.1:8080", help="Dirección de ZOGAL CCTV (conector zogal)")
    return parser.parse_args()


def main():
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    argumentos = leer_argumentos()
    cola = Cola(argumentos.cola)
    publicador = Publicador(cola, argumentos.edificio, argumentos.mqtt_host, argumentos.mqtt_port)
    detener = threading.Event()

    def emitir(evento):
        cola.agregar(evento.id, evento.a_json(argumentos.edificio))
        logger.info("Evento %s en cola (%d pendientes)", evento.tipo, cola.cantidad())

    hilos = []
    for nombre in argumentos.conector or ["simulador"]:
        conector = CONECTORES[nombre](argumentos)
        hilo = threading.Thread(target=conector.ejecutar, args=(emitir, detener), name=nombre, daemon=True)
        hilo.start()
        hilos.append(hilo)
        logger.info("Conector %s iniciado", nombre)

    publicador.conectar()
    logger.info("Agente del edificio %s enviando a %s:%s", argumentos.edificio, argumentos.mqtt_host, argumentos.mqtt_port)
    conectado = None
    try:
        while True:
            if publicador.cliente.is_connected() != conectado:
                conectado = publicador.cliente.is_connected()
                logger.info("Conexión con la nube: %s", "activa" if conectado else "cortada, guardando en cola")
            enviados = publicador.enviar_pendientes()
            if enviados:
                logger.info("Enviados %d eventos", enviados)
            time.sleep(1)
    except KeyboardInterrupt:
        logger.info("Deteniendo agente (%d eventos quedan en cola)", cola.cantidad())
    finally:
        detener.set()
        for hilo in hilos:
            hilo.join(timeout=5)
        publicador.desconectar()
        cola.cerrar()


if __name__ == "__main__":
    main()
