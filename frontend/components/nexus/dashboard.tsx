
'use client'

import { useEffect, useState } from 'react'
import { LEAK_ID } from '@/lib/demo-data'
import {
  fetchDashboardData,
  fetchForecastData,
  type DashboardResponse,
  type ForecastResponse,
} from '@/lib/worldsim-api'
import { Analytics } from './analytics'
import { KpiCards } from './kpi-cards'
import { ModuleView } from './module-view'
import { NAV_ITEMS, type ViewId } from './nav-items'
import { NetworkView } from './network-view'
import { OperationsPanel } from './operations-panel'
import { Sidebar } from './sidebar'
import { TopBar } from './top-bar'

export function Dashboard() {
  const [view, setView] = useState<ViewId>('command')
  const [mode, setMode] = useState<'night' | 'day'>('night')
  const [selectedId, setSelectedId] = useState<string | null>(LEAK_ID)
  const [navOpen, setNavOpen] = useState(false)

  const [dashboardData, setDashboardData] =
    useState<DashboardResponse | null>(null)

  const [forecastData, setForecastData] =
    useState<ForecastResponse | null>(null)

  const [apiStatus, setApiStatus] =
    useState<'loading' | 'connected' | 'error'>('loading')

  const [apiError, setApiError] = useState<string | null>(null)

  useEffect(() => {
    document.documentElement.classList.toggle('dark', mode === 'night')
  }, [mode])

  useEffect(() => {
    let cancelled = false

    async function loadDashboard() {
      try {
        const [dashboardResult, forecastResult] = await Promise.all([
          fetchDashboardData(),
          fetchForecastData(),
        ])

        if (!cancelled) {
          setDashboardData(dashboardResult)
          setForecastData(forecastResult)
          setApiStatus('connected')
          setApiError(null)
        }
      } catch (error) {
        if (!cancelled) {
          setApiStatus('error')
          setApiError(
            error instanceof Error
              ? error.message
              : 'Could not connect to the WorldSim API.',
          )
        }
      }
    }

    loadDashboard()

    return () => {
      cancelled = true
    }
  }, [])

  const activeItem = NAV_ITEMS.find((n) => n.id === view)!

  const leakScenarios =
    dashboardData?.summary.leak_scenarios ?? 0

  return (
    <div className="flex min-h-dvh">
      <Sidebar
        active={view}
        onNavigate={setView}
        mobileOpen={navOpen}
        onClose={() => setNavOpen(false)}
      />

      <div className="flex min-w-0 flex-1 flex-col">
        <TopBar
          title={activeItem.label}
          mode={mode}
          onToggleMode={() =>
            setMode((m) => (m === 'night' ? 'day' : 'night'))
          }
          onOpenNav={() => setNavOpen(true)}
          leakScenarios={leakScenarios}
          apiStatus={apiStatus}
        />

        <main className="flex flex-1 flex-col gap-5 p-4 md:p-6">
          {apiError && (
            <div className="rounded-md border border-destructive/30 bg-destructive/5 px-4 py-3 text-sm text-destructive">
              Could not load WorldSim data: {apiError}
              <p className="mt-1 text-xs text-muted-foreground">
                Check that the FastAPI backend is running on port 8000.
              </p>
            </div>
          )}

          {view === 'command' && (
            <>
              {dashboardData ? (
                <KpiCards summary={dashboardData.summary} />
              ) : (
                <section className="panel grid grid-cols-1 gap-4 p-5 sm:grid-cols-2 xl:grid-cols-4">
                  {Array.from({ length: 4 }).map((_, i) => (
                    <div key={i} className="flex flex-col gap-3">
                      <div className="h-3 w-36 animate-pulse rounded bg-secondary" />
                      <div className="h-9 w-24 animate-pulse rounded bg-secondary" />
                      <div className="h-3 w-28 animate-pulse rounded bg-secondary" />
                    </div>
                  ))}
                </section>
              )}

              <div className="grid grid-cols-1 gap-5 xl:grid-cols-[minmax(0,1fr)_22rem]">
                <NetworkView
                  mode={mode}
                  selectedId={selectedId}
                  onSelect={setSelectedId}
                  className="h-[28rem] md:h-[36rem]"
                />

                <OperationsPanel
                  selectedId={selectedId}
                  onSelect={setSelectedId}
                  className="h-[40rem] xl:h-[36rem]"
                />
              </div>

              {dashboardData && forecastData ? (
                <Analytics
                  dashboard={dashboardData}
                  forecast={forecastData}
                />
              ) : (
                <section className="panel p-5 text-sm text-muted-foreground">
                  Loading simulation analytics...
                </section>
              )}
            </>
          )}

          {view === 'explorer' && (
            <NetworkView
              mode={mode}
              selectedId={selectedId}
              onSelect={setSelectedId}
              className="h-[calc(100dvh-7rem)] min-h-[28rem]"
            />
          )}

          {view !== 'command' && view !== 'explorer' && (
            <ModuleView
              item={activeItem}
              onBack={() => setView('command')}
            />
          )}

          <footer className="pt-2 text-center font-mono text-[10px] uppercase tracking-[0.18em] text-muted-foreground">
            Simulation dataset · {dashboardData?.summary.total_scenarios ?? '—'} scenarios · WorldSim Nexus
          </footer>
        </main>
      </div>
    </div>
  )
}
