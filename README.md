# Plataforma de Seguridad Integrada

Consola web que unifica control de acceso, incendio, CCTV, intrusión y citofonía.
Esta versión es la prueba de concepto: agente (simulado) → MQTT → Django → consola en tiempo real.

## Requisitos

Docker Desktop y Python 3.12 o superior (en Windows, dentro de WSL 2).

## Puesta en marcha

```bash
cp .env.example .env
docker compose up -d                      # PostgreSQL, Redis y Mosquitto

cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py crear_datos_demo
python manage.py createsuperuser          # opcional, para /admin
```

Luego, en tres terminales dentro de `backend/`:

```bash
python manage.py runserver                # consola en http://localhost:8000
python manage.py escuchar_mqtt            # worker que guarda los eventos
cd ../edge && python agente.py            # agente del edificio (conector simulado)
```

`python manage.py simular_eventos` sigue disponible para pruebas rápidas sin agente.

Los eventos aparecen en la consola sin recargar la página. Las alarmas se marcan en rojo.

## Tests

```bash
cd backend && pytest
cd ../edge && pytest
```

Sin `POSTGRES_HOST` ni `REDIS_URL` en el entorno, los tests usan SQLite y una capa de canales en memoria.

## Estructura

```
backend/        Django
  edificios/    clientes y edificios
  dispositivos/ equipos y su ubicación
  eventos/      modelo único de evento, worker MQTT, consola
edge/           agente de cada edificio: cola local, envío MQTT y conectores por marca
docs/           formato de evento y decisiones
```
