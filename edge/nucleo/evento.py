"""Formato común de evento (ver docs/formato-evento.md)."""

import json
import uuid
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone

SISTEMAS = ("acceso", "incendio", "cctv", "intrusion", "citofonia")


@dataclass
class Evento:
    sistema: str
    tipo: str
    gravedad: int = 0
    descripcion: str = ""
    dispositivo: str = ""
    datos: dict = field(default_factory=dict)
    # Hora según el equipo; si el conector no la tiene, la del agente.
    ocurrido_en: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    # Se genera aquí para que un reenvío no cree duplicados en la nube.
    id: str = field(default_factory=lambda: str(uuid.uuid4()))

    def __post_init__(self):
        if self.sistema not in SISTEMAS:
            raise ValueError(f"Sistema desconocido: {self.sistema}")
        if self.gravedad not in (0, 1, 2):
            raise ValueError(f"Gravedad desconocida: {self.gravedad}")

    def a_json(self, edificio):
        return json.dumps({"edificio": edificio, **asdict(self)}, ensure_ascii=False)
