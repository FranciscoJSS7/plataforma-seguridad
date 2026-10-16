# Formato común de evento

Cada agente publica en el tópico MQTT `edificios/<codigo-edificio>/eventos` (QoS 1) un JSON así:

```json
{
  "id": "6f1c2a7e-6c1b-4f7e-9a51-2f3b8c0d9e11",
  "edificio": "demo",
  "dispositivo": "zk-uca-01",
  "sistema": "acceso",
  "tipo": "puerta_forzada",
  "gravedad": 2,
  "descripcion": "Apertura sin autorización, acceso norte",
  "ocurrido_en": "2026-10-16T10:00:00-03:00",
  "datos": {}
}
```

| Campo | Obligatorio | Detalle |
| --- | --- | --- |
| id | sí | UUID generado por el agente. Si llega dos veces, se guarda una sola. |
| edificio | sí | Código del edificio registrado en la plataforma. |
| dispositivo | no | Código del equipo. Si no existe, se registra solo. |
| sistema | sí | `acceso`, `incendio`, `cctv`, `intrusion` o `citofonia`. |
| tipo | sí | Tipo de evento en minúsculas con guion bajo. |
| gravedad | no | 0 normal, 1 anormal, 2 alarma (igual que `eventLevel` de CVSecurity). |
| descripcion | no | Texto corto para la consola. |
| ocurrido_en | sí | Fecha ISO 8601 con zona horaria, según el equipo. |
| datos | no | Datos originales de la marca, sin interpretar. |

El backend nunca conoce marcas: cada conector del agente traduce al formato de arriba.
