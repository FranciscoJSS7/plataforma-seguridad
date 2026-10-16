import pytest
from channels.testing import WebsocketCommunicator

from config.asgi import application
from eventos.procesamiento import GRUPO_CONSOLA


def test_pagina_consola(client, db):
    respuesta = client.get("/")
    assert respuesta.status_code == 200
    assert "Consola de eventos" in respuesta.content.decode()


@pytest.mark.asyncio
async def test_websocket_recibe_eventos():
    from channels.layers import get_channel_layer

    comunicador = WebsocketCommunicator(application, "/ws/consola/")
    conectado, _ = await comunicador.connect()
    assert conectado
    await get_channel_layer().group_send(GRUPO_CONSOLA, {"type": "evento.nuevo", "evento": {"tipo": "prueba"}})
    assert await comunicador.receive_json_from() == {"tipo": "prueba"}
    await comunicador.disconnect()
