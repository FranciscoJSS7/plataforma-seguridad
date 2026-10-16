from nucleo.cola import Cola


def test_mantiene_orden_y_borra_al_confirmar(tmp_path):
    cola = Cola(tmp_path / "cola.sqlite3")
    cola.agregar("a", "1")
    cola.agregar("b", "2")
    assert cola.pendientes() == [("a", "1"), ("b", "2")]
    cola.confirmar("a")
    assert cola.pendientes() == [("b", "2")]


def test_sobrevive_a_un_reinicio(tmp_path):
    ruta = tmp_path / "cola.sqlite3"
    cola = Cola(ruta)
    cola.agregar("a", "1")
    cola.cerrar()
    assert Cola(ruta).pendientes() == [("a", "1")]


def test_no_duplica_el_mismo_evento(tmp_path):
    cola = Cola(tmp_path / "cola.sqlite3")
    cola.agregar("a", "1")
    cola.agregar("a", "1")
    assert cola.cantidad() == 1
