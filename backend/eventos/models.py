import uuid

from django.db import models

from dispositivos.models import Dispositivo, Sistema
from edificios.models import Edificio


class Gravedad(models.IntegerChoices):
    # Mismos valores que eventLevel de ZKBio CVSecurity.
    NORMAL = 0, "Normal"
    ANORMAL = 1, "Anormal"
    ALARMA = 2, "Alarma"


class Evento(models.Model):
    # El id lo genera el agente, así un reenvío no crea duplicados.
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    edificio = models.ForeignKey(Edificio, on_delete=models.PROTECT, related_name="eventos")
    dispositivo = models.ForeignKey(
        Dispositivo, on_delete=models.SET_NULL, null=True, blank=True, related_name="eventos"
    )
    sistema = models.CharField(max_length=20, choices=Sistema.choices)
    tipo = models.CharField(max_length=100)
    gravedad = models.PositiveSmallIntegerField(choices=Gravedad.choices, default=Gravedad.NORMAL)
    descripcion = models.CharField(max_length=300, blank=True)
    ocurrido_en = models.DateTimeField()
    recibido_en = models.DateTimeField(auto_now_add=True)
    datos = models.JSONField(default=dict, blank=True)

    class Meta:
        ordering = ["-ocurrido_en"]
        indexes = [models.Index(fields=["edificio", "-ocurrido_en"])]

    def __str__(self):
        return f"{self.ocurrido_en:%Y-%m-%d %H:%M:%S} {self.tipo}"

    def como_dict(self):
        return {
            "id": str(self.id),
            "edificio": self.edificio.nombre,
            "dispositivo": str(self.dispositivo) if self.dispositivo else "",
            "sistema": self.get_sistema_display(),
            "tipo": self.tipo,
            "gravedad": self.gravedad,
            "descripcion": self.descripcion,
            "ocurrido_en": self.ocurrido_en.isoformat(),
        }
