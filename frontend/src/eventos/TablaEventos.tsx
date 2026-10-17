import type { Evento, Gravedad } from './tipos'

const COLOR_FILA: Record<Gravedad, string> = {
  0: 'bg-white',
  1: 'bg-amber-50',
  2: 'bg-red-50 font-semibold',
}

const ETIQUETA_GRAVEDAD: Record<Gravedad, { texto: string; clase: string }> = {
  0: { texto: 'Info', clase: 'bg-slate-100 text-slate-700' },
  1: { texto: 'Advertencia', clase: 'bg-amber-100 text-amber-800' },
  2: { texto: 'Alarma', clase: 'bg-red-100 text-red-800' },
}

interface Props {
  eventos: Evento[]
  nuevos: Set<string>
}

export function TablaEventos({ eventos, nuevos }: Props) {
  if (eventos.length === 0) {
    return <p className="rounded-lg bg-white p-6 text-sm text-slate-500">Aún no hay eventos.</p>
  }

  return (
    <div className="overflow-x-auto rounded-lg border border-slate-200 bg-white">
      <table className="w-full text-left text-sm">
        <thead className="bg-slate-100 text-slate-600">
          <tr>
            {['Hora', 'Gravedad', 'Edificio', 'Sistema', 'Evento', 'Dispositivo', 'Detalle'].map((titulo) => (
              <th key={titulo} className="px-3 py-2 font-medium">{titulo}</th>
            ))}
          </tr>
        </thead>
        <tbody>
          {eventos.map((evento) => {
            const etiqueta = ETIQUETA_GRAVEDAD[evento.gravedad]
            return (
              <tr
                key={evento.id}
                className={`border-t border-slate-100 ${COLOR_FILA[evento.gravedad]}`}
                style={nuevos.has(evento.id) ? { animation: 'destello 1.5s ease-out' } : undefined}
              >
                <td className="whitespace-nowrap px-3 py-2">
                  {new Date(evento.ocurrido_en).toLocaleString('es-CL')}
                </td>
                <td className="px-3 py-2">
                  <span className={`rounded px-2 py-0.5 text-xs ${etiqueta.clase}`}>{etiqueta.texto}</span>
                </td>
                <td className="px-3 py-2">{evento.edificio}</td>
                <td className="px-3 py-2">{evento.sistema}</td>
                <td className="px-3 py-2">{evento.tipo}</td>
                <td className="px-3 py-2">{evento.dispositivo || '—'}</td>
                <td className="px-3 py-2">{evento.descripcion}</td>
              </tr>
            )
          })}
        </tbody>
      </table>
    </div>
  )
}
