from django.core.management.base import BaseCommand

from edificios.models import Cliente, Edificio


class Command(BaseCommand):
    help = "Crea un cliente y un edificio de prueba con código 'demo'."

    def handle(self, *args, **options):
        cliente, _ = Cliente.objects.get_or_create(nombre="Cliente demo")
        edificio, creado = Edificio.objects.get_or_create(
            codigo="demo", defaults={"cliente": cliente, "nombre": "Edificio demo"}
        )
        estado = "creado" if creado else "ya existía"
        self.stdout.write(self.style.SUCCESS(f"Edificio '{edificio.codigo}' {estado}"))
