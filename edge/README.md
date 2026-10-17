# Agente del edificio

Corre en la red del edificio (VLAN 30 en el diseño de referencia), lee los equipos
con un conector por marca y envía los eventos a la nube en el formato común
(`docs/formato-evento.md`). Solo abre conexiones salientes y nunca controla los equipos.

## Cómo funciona

1. Cada conector corre en su propio hilo y entrega eventos con `emitir(evento)`.
2. El evento se guarda primero en la cola local (`cola.sqlite3`).
3. El publicador envía la cola en orden por MQTT y borra cada evento solo cuando
   el broker confirma que lo recibió (QoS 1).
4. Si se corta internet, los eventos se acumulan en la cola y se envían al volver.
   Si el agente se reinicia, la cola sigue en el disco.

Cada evento lleva un `id` propio, así que si se envía dos veces la nube lo guarda una sola.

## Uso

Con el entorno virtual de `backend` activo (usa las mismas librerías):

```bash
cd edge
python agente.py --edificio demo
```

Opciones: `--mqtt-host`, `--mqtt-port`, `--cola` (archivo de la cola) y `--conector`
(`simulador` o `zogal`; se puede repetir para usar varios a la vez).

## Conectores

| Conector | Qué lee | Opciones |
|---|---|---|
| `simulador` | Inventa eventos de acceso e incendio para pruebas | — |
| `zogal` | Alertas de supervisión de ZOGAL CCTV, la app de video que corre en el mismo PC: cámara o NVR fuera de línea, falla de disco, cámara que no graba, reloj desfasado, pocos días de grabación | `--zogal-url` (por defecto `http://127.0.0.1:8080`) |

El conector `zogal` consulta `GET /api/health/alerts` cada 60 s. Cada alerta llega a la consola
como evento de `cctv` (`bad` → gravedad 2, `warn` → 1), y cuando ZOGAL la cierra llega un evento
`..._resuelto`. Si ZOGAL deja de responder, llega el aviso `servicio_video_sin_respuesta`.

```bash
python agente.py --edificio demo --conector zogal
```

## Agregar un conector

Crear `conectores/<marca>.py` con una clase que herede de `nucleo.conector.Conector`
e implemente `ejecutar(emitir, detener)`, y registrarla en `CONECTORES` dentro de `agente.py`.

## Tests

```bash
cd edge && pytest
```
