// Mismo formato que Evento.como_dict() en el backend (ver docs/formato-evento.md).
export type Gravedad = 0 | 1 | 2

export interface Evento {
  id: string
  edificio: string
  dispositivo: string
  sistema: string
  tipo: string
  gravedad: Gravedad
  descripcion: string
  ocurrido_en: string
}
