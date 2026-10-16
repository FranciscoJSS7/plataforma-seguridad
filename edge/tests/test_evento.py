import json

import pytest

from nucleo.evento import Evento

# Campos que exige el backend (backend/eventos/procesamiento.py).
OBLIGATORIOS = ("id", "edificio", "sistema", "tipo", "ocurrido_en")


def test_json_trae_lo_que_pide_el_backend():
    mensaje = json.loads(Evento(sistema="acceso", tipo="acceso_concedido").a_json("demo"))
    for campo in OBLIGATORIOS:
        assert mensaje[campo]
    assert mensaje["edificio"] == "demo"
    assert mensaje["ocurrido_en"].endswith("+00:00")


def test_cada_evento_tiene_id_propio():
    assert Evento(sistema="acceso", tipo="x").id != Evento(sistema="acceso", tipo="x").id


@pytest.mark.parametrize("cambios", [{"sistema": "ascensor"}, {"gravedad": 5}])
def test_rechaza_valores_invalidos(cambios):
    datos = {"sistema": "acceso", "tipo": "x", **cambios}
    with pytest.raises(ValueError):
        Evento(**datos)
