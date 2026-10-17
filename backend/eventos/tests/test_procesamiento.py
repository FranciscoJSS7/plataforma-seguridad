import json
import uuid

import pytest
from channels.layers import get_channel_layer
from asgiref.sync import async_to_sync

from edificios.models import Cliente, Edificio
from eventos.models import Evento
from eventos.procesamiento import GRUPO_CONSOLA, MensajeInvalido, procesar_mensaje


@pytest.fixture
def edificio(db):
    cliente = Cliente.objects.create(nombre="Cliente")
    return Edificio.objects.create(cliente=cliente, codigo="demo", nombre="Edificio demo")


def mensaje(**cambios):
    datos = {
        "id": str(uuid.uuid4()),
        "edificio": "demo",
        "dispositivo": "zk-uca-01",
        "sistema": "acceso",
        "tipo": "acceso_concedido",
        "gravedad": 0,
        "ocurrido_en": "2026-10-16T10:00:00-03:00",
    }
    datos.update(cambios)
    return json.dumps(datos)


def test_guarda_evento_y_registra_dispositivo(edificio):
    evento, creado = procesar_mensaje(mensaje())
    assert creado
    assert evento.edificio == edificio
    assert evento.dispositivo.codigo == "zk-uca-01"
    assert evento.dispositivo.sistema == "acceso"


def test_reenvio_no_duplica(edificio):
    payload = mensaje()
    procesar_mensaje(payload)
    _, creado = procesar_mensaje(payload)
    assert not creado
    assert Evento.objects.count() == 1


def test_avisa_a_la_consola(edificio):
    channel_layer = get_channel_layer()
    canal = async_to_sync(channel_layer.new_channel)()
    async_to_sync(channel_layer.group_add)(GRUPO_CONSOLA, canal)
    procesar_mensaje(mensaje(tipo="puerta_forzada", gravedad=2))
    recibido = async_to_sync(channel_layer.receive)(canal)
    assert recibido["evento"]["tipo"] == "puerta_forzada"
    assert recibido["evento"]["gravedad"] == 2


@pytest.mark.parametrize(
    "payload",
    [
        "no es json",
        mensaje(edificio="otro"),
        mensaje(sistema="ascensor"),
        mensaje(gravedad=5),
        mensaje(ocurrido_en="2026-10-16T10:00:00"),
        json.dumps({"edificio": "demo"}),
    ],
)
def test_rechaza_mensajes_invalidos(edificio, payload):
    with pytest.raises(MensajeInvalido):
        procesar_mensaje(payload)
    assert Evento.objects.count() == 0


def test_api_entrega_ultimos_eventos(client, edificio):
    procesar_mensaje(mensaje(tipo="puerta_forzada", gravedad=2))
    respuesta = client.get("/api/eventos/")
    assert respuesta.status_code == 200
    [evento] = respuesta.json()
    assert evento["tipo"] == "puerta_forzada"
    assert evento["gravedad"] == 2
