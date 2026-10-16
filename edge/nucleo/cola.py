"""Cola local en SQLite: guarda los eventos hasta que la nube confirma que llegaron.

Si se corta internet o se reinicia el agente, nada se pierde: al volver la
conexión se envían en el mismo orden en que ocurrieron.
"""

import sqlite3
import threading


class Cola:
    def __init__(self, ruta):
        self._conexion = sqlite3.connect(ruta, check_same_thread=False)
        self._candado = threading.Lock()
        with self._candado, self._conexion:
            self._conexion.execute(
                "CREATE TABLE IF NOT EXISTS pendientes ("
                " orden INTEGER PRIMARY KEY AUTOINCREMENT,"
                " id TEXT UNIQUE NOT NULL,"
                " mensaje TEXT NOT NULL)"
            )

    def agregar(self, id_evento, mensaje):
        with self._candado, self._conexion:
            self._conexion.execute(
                "INSERT OR IGNORE INTO pendientes (id, mensaje) VALUES (?, ?)", (id_evento, mensaje)
            )

    def pendientes(self, limite=100):
        with self._candado:
            return self._conexion.execute(
                "SELECT id, mensaje FROM pendientes ORDER BY orden LIMIT ?", (limite,)
            ).fetchall()

    def confirmar(self, id_evento):
        with self._candado, self._conexion:
            self._conexion.execute("DELETE FROM pendientes WHERE id = ?", (id_evento,))

    def cantidad(self):
        with self._candado:
            return self._conexion.execute("SELECT COUNT(*) FROM pendientes").fetchone()[0]

    def cerrar(self):
        with self._candado:
            self._conexion.close()
