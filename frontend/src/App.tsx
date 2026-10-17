import { TablaEventos } from './eventos/TablaEventos'
import { useEventos, type EstadoConexion } from './eventos/useEventos'

const TEXTO_ESTADO: Record<EstadoConexion, { texto: string; punto: string }> = {
  'conectando': { texto: 'Conectando…', punto: 'bg-slate-400' },
  'en-vivo': { texto: 'En vivo', punto: 'bg-emerald-500' },
  'reintentando': { texto: 'Sin conexión, reintentando…', punto: 'bg-red-500' },
}

export default function App() {
  const { eventos, nuevos, estado } = useEventos()
  const indicador = TEXTO_ESTADO[estado]

  return (
    <div className="min-h-screen bg-slate-50 text-slate-900">
      <header className="border-b border-slate-200 bg-white px-6 py-4">
        <h1 className="text-lg font-semibold">Consola de eventos</h1>
        <p className="mt-1 flex items-center gap-2 text-sm text-slate-500">
          <span className={`inline-block size-2 rounded-full ${indicador.punto}`} />
          {indicador.texto}
        </p>
      </header>
      <main className="p-6">
        <TablaEventos eventos={eventos} nuevos={nuevos} />
      </main>
    </div>
  )
}
