from urllib.error import URLError

from conectores.zogal_cctv import ZogalCCTV, eventos_de_alerta, tipo_de


def alerta(**cambios):
    datos = {"id": 7, "key": "dev3:rec2", "device_id": 3, "severity": "bad",
             "message": "NVR torre A: Acceso norte no está grabando",
             "ts_start": 1792200000, "ts_end": None, "ack": 0}
    datos.update(cambios)
    return datos


def test_traduce_tipos_de_alerta():
    assert tipo_de("dev3:offline") == "equipo_fuera_de_linea"
    assert tipo_de("dev3:ch12:offline") == "camara_sin_conexion"
    assert tipo_de("dev3:disk1") == "falla_disco"
    assert tipo_de("dev3:nodisk") == "sin_discos"
    assert tipo_de("dev3:rec2") == "camara_no_graba"
    assert tipo_de("dev3:clock") == "reloj_desfasado"
    assert tipo_de("dev3:retention") == "retencion_baja"
    assert tipo_de("dev3:algo_nuevo") == "alerta_cctv"


def test_alerta_abierta_da_un_evento_de_cctv():
    [evento] = eventos_de_alerta(alerta(), "http://zogal")
    assert evento.sistema == "cctv"
    assert evento.tipo == "camara_no_graba"
    assert evento.gravedad == 2
    assert evento.dispositivo == "zogal-3"
    assert evento.ocurrido_en.startswith("2026-")


def test_alerta_cerrada_agrega_evento_resuelto():
    abierta, cerrada = eventos_de_alerta(alerta(severity="warn", ts_end=1792203600), "http://zogal")
    assert abierta.gravedad == 1
    assert cerrada.tipo == "camara_no_graba_resuelto"
    assert cerrada.gravedad == 0


def test_misma_alerta_mismo_id_aunque_se_reinicie_el_agente():
    assert eventos_de_alerta(alerta(), "http://zogal")[0].id == eventos_de_alerta(alerta(), "http://zogal")[0].id


def test_no_repite_eventos_entre_consultas():
    respuestas = [[alerta()], [alerta()], [alerta(ts_end=1792203600)]]
    conector = ZogalCCTV("http://zogal", obtener=lambda url: respuestas.pop(0))
    emitidos = []
    for _ in range(3):
        conector.revisar(emitidos.append)
    assert [e.tipo for e in emitidos] == ["camara_no_graba", "camara_no_graba_resuelto"]


def test_avisa_cuando_zogal_no_responde_y_cuando_vuelve():
    def falla(url):
        raise URLError("conexión rechazada")

    conector = ZogalCCTV("http://zogal", obtener=falla)
    emitidos = []
    conector.revisar(emitidos.append)
    conector.revisar(emitidos.append)          # sigue caído: no repite el aviso
    conector.obtener = lambda url: []
    conector.revisar(emitidos.append)
    assert [e.tipo for e in emitidos] == ["servicio_video_sin_respuesta", "servicio_video_sin_respuesta_resuelto"]
