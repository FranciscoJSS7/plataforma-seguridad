from nucleo.cola import Cola
from nucleo.publicador import Publicador


class InfoFalsa:
    def __init__(self, publicado):
        self.publicado = publicado

    def wait_for_publish(self, timeout=None):
        pass

    def is_published(self):
        return self.publicado


class ClienteFalso:
    """Imita al cliente MQTT: puede estar conectado o no, y fallar después de N envíos."""

    def __init__(self, conectado=True, fallar_desde=None):
        self.conectado = conectado
        self.fallar_desde = fallar_desde
        self.publicados = []

    def is_connected(self):
        return self.conectado

    def publish(self, topico, mensaje, qos):
        if self.fallar_desde is not None and len(self.publicados) >= self.fallar_desde:
            return InfoFalsa(False)
        self.publicados.append((topico, mensaje))
        return InfoFalsa(True)


def cola_con(tmp_path, *ids):
    cola = Cola(tmp_path / "cola.sqlite3")
    for id_evento in ids:
        cola.agregar(id_evento, f"mensaje-{id_evento}")
    return cola


def test_envia_en_orden_y_vacia_la_cola(tmp_path):
    cola = cola_con(tmp_path, "a", "b")
    cliente = ClienteFalso()
    assert Publicador(cola, "demo", "x", 1, cliente=cliente).enviar_pendientes() == 2
    assert cliente.publicados == [("edificios/demo/eventos", "mensaje-a"), ("edificios/demo/eventos", "mensaje-b")]
    assert cola.cantidad() == 0


def test_sin_conexion_guarda_todo(tmp_path):
    cola = cola_con(tmp_path, "a", "b")
    assert Publicador(cola, "demo", "x", 1, cliente=ClienteFalso(conectado=False)).enviar_pendientes() == 0
    assert cola.cantidad() == 2


def test_si_se_corta_a_mitad_conserva_el_resto(tmp_path):
    cola = cola_con(tmp_path, "a", "b", "c")
    cliente = ClienteFalso(fallar_desde=1)
    assert Publicador(cola, "demo", "x", 1, cliente=cliente).enviar_pendientes() == 1
    assert [id_evento for id_evento, _ in cola.pendientes()] == ["b", "c"]
