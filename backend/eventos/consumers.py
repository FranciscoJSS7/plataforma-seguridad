from channels.generic.websocket import AsyncJsonWebsocketConsumer

from .procesamiento import GRUPO_CONSOLA


class ConsolaConsumer(AsyncJsonWebsocketConsumer):
    async def connect(self):
        await self.channel_layer.group_add(GRUPO_CONSOLA, self.channel_name)
        await self.accept()

    async def disconnect(self, code):
        await self.channel_layer.group_discard(GRUPO_CONSOLA, self.channel_name)

    async def evento_nuevo(self, mensaje):
        await self.send_json(mensaje["evento"])
