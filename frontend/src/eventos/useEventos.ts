import { useEffect, useState } from 'react'
import type { Evento } from './tipos'

const MAXIMO = 200

export type EstadoConexion = 'conectando' | 'en-vivo' | 'reintentando'

// Carga los últimos eventos y luego escucha los nuevos por WebSocket,
// reconectando solo si se corta.
export function useEventos() {
  const [eventos, setEventos] = useState<Evento[]>([])
  const [nuevos, setNuevos] = useState<Set<string>>(new Set())
  const [estado, setEstado] = useState<EstadoConexion>('conectando')

  useEffect(() => {
    fetch('/api/eventos/')
      .then((r) => r.json())
      .then((iniciales: Evento[]) =>
        setEventos((actuales) => unir(actuales, iniciales)),
      )
      .catch(() => {})
  }, [])

  useEffect(() => {
    let ws: WebSocket
    let reintento: number
    let cerrado = false

    function conectar() {
      const protocolo = location.protocol === 'https:' ? 'wss' : 'ws'
      ws = new WebSocket(`${protocolo}://${location.host}/ws/consola/`)
      ws.onopen = () => setEstado('en-vivo')
      ws.onmessage = (mensaje) => {
        const evento: Evento = JSON.parse(mensaje.data)
        setEventos((actuales) => unir([evento], actuales))
        setNuevos((actuales) => new Set(actuales).add(evento.id))
      }
      ws.onclose = () => {
        if (cerrado) return
        setEstado('reintentando')
        reintento = window.setTimeout(conectar, 3000)
      }
    }

    conectar()
    return () => {
      cerrado = true
      window.clearTimeout(reintento)
      ws.close()
    }
  }, [])

  return { eventos, nuevos, estado }
}

// Junta dos listas sin repetir ids, la primera adelante, y corta en MAXIMO.
function unir(primeros: Evento[], resto: Evento[]): Evento[] {
  const vistos = new Set(primeros.map((e) => e.id))
  return [...primeros, ...resto.filter((e) => !vistos.has(e.id))].slice(0, MAXIMO)
}
