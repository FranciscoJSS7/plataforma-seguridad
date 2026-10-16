from django.db import models


class Cliente(models.Model):
    nombre = models.CharField(max_length=200)

    def __str__(self):
        return self.nombre


class Edificio(models.Model):
    cliente = models.ForeignKey(Cliente, on_delete=models.PROTECT, related_name="edificios")
    # El agente se identifica con este código en el tópico MQTT.
    codigo = models.SlugField(unique=True)
    nombre = models.CharField(max_length=200)
    direccion = models.CharField(max_length=300, blank=True)

    def __str__(self):
        return self.nombre
