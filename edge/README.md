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
(por ahora solo `simulador`).

## Agregar un conector

Crear `conectores/<marca>.py` con una clase que herede de `nucleo.conector.Conector`
e implemente `ejecutar(emitir, detener)`, y registrarla en `CONECTORES` dentro de `agente.py`.

## Tests

```bash
cd edge && pytest
```
