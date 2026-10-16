from django.db import models

from edificios.models import Edificio


class Sistema(models.TextChoices):
    ACCESO = "acceso", "Control de acceso"
    INCENDIO = "incendio", "Incendio"
    CCTV = "cctv", "CCTV"
    INTRUSION = "intrusion", "Intrusión"
    CITOFONIA = "citofonia", "Citofonía"


class Dispositivo(models.Model):
    edificio = models.ForeignKey(Edificio, on_delete=models.CASCADE, related_name="dispositivos")
    # Identificador que usa el agente (por ejemplo el número de serie).
    codigo = models.CharField(max_length=100)
    nombre = models.CharField(max_length=200, blank=True)
    sistema = models.CharField(max_length=20, choices=Sistema.choices)
    marca = models.CharField(max_length=100, blank=True)
    modelo = models.CharField(max_length=100, blank=True)
    ubicacion = models.CharField(max_length=200, blank=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["edificio", "codigo"], name="dispositivo_unico_por_edificio")
        ]

    def __str__(self):
        return self.nombre or self.codigo
