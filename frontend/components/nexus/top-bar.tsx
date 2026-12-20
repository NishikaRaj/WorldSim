'use client'

import { Bell, Menu, Moon, Sun, Wifi } from 'lucide-react'
import { useEffect, useState } from 'react'

type TopBarProps = {
  title: string
  mode: 'night' | 'day'
  onToggleMode: () => void
  onOpenNav: () => void
  leakScenarios: number
  apiStatus: 'loading' | 'connected' | 'error'
}

function useClock() {
  const [now, setNow] = useState<Date | null>(null)

  useEffect(() => {
    setNow(new Date())
    const id = setInterval(() => setNow(new Date()), 1000)
    return () => clearInterval(id)
  }, [])

  return now
}

export function TopBar({
  title,
  mode,
  onToggleMode,
  onOpenNav,
  leakScenarios,
  apiStatus,
}: TopBarProps) {
  const now = useClock()

  const statusLabel = {
    loading: 'Connecting',
    connected: 'API Connected',
    error: 'API Offline',
  }[apiStatus]

  return (
    <header className="sticky top-0 z-30 flex h-16 items-center gap-3 border-b border-border bg-background/85 px-4 backdrop-blur-xl md:px-6">
      <button
        type="button"
        onClick={onOpenNav}
        className="rounded-md p-2 text-muted-foreground hover:bg-secondary hover:text-foreground lg:hidden"
        aria-label="Open navigation"
      >
        <Menu className="size-5" />
      </button>

      <div className="flex min-w-0 flex-col leading-tight">
        <h1 className="truncate text-base font-semibold tracking-tight md:text-lg">
          {title}
        </h1>
        <p className="hidden font-mono text-[10px] uppercase tracking-[0.18em] text-muted-foreground sm:block">
          Water Distribution Network · WorldSim
        </p>
      </div>

      <div className="ml-auto flex items-center gap-2 md:gap-3">
        <dl className="hidden items-center rounded-md border border-border md:flex">
          <div className="flex items-center gap-2 px-3 py-1.5">
            <span
              className={`size-1.5 rounded-full ${
                apiStatus === 'connected'
                  ? 'bg-success'
                  : apiStatus === 'error'
                    ? 'bg-destructive'
                    : 'bg-warning'
              }`}
            />
            <dt className="sr-only">Backend status</dt>
            <dd className="text-xs font-medium">{statusLabel}</dd>
          </div>

          <div className="flex items-center gap-2 border-l border-border px-3 py-1.5">
            <Wifi className="size-3.5 text-muted-foreground" aria-hidden />
            <dt className="text-xs text-muted-foreground">Dataset</dt>
            <dd className="font-mono text-xs tabular-nums">Simulation</dd>
          </div>
        </dl>

        <time
          className="hidden flex-col items-end leading-tight sm:flex"
          dateTime={now?.toISOString()}
          suppressHydrationWarning
        >
          <span className="font-mono text-sm tabular-nums">
            {now
              ? now.toLocaleTimeString('en-GB', {
                  hour: '2-digit',
                  minute: '2-digit',
                  second: '2-digit',
                })
              : '--:--:--'}
          </span>
          <span className="font-mono text-[10px] text-muted-foreground">
            {now
              ? now.toLocaleDateString('en-GB', {
                  weekday: 'short',
                  day: '2-digit',
                  month: 'short',
                  year: 'numeric',
                })
              : '—'}
          </span>
        </time>

        <div className="mx-1 hidden h-8 w-px bg-border sm:block" />

        <button
          type="button"
          onClick={onToggleMode}
          className="flex size-9 items-center justify-center rounded-md border border-border text-muted-foreground transition-colors hover:bg-secondary hover:text-foreground"
          aria-label={mode === 'night' ? 'Switch to day mode' : 'Switch to night mode'}
        >
          {mode === 'night' ? (
            <Sun className="size-4" />
          ) : (
            <Moon className="size-4" />
          )}
        </button>

        <button
          type="button"
          className="relative flex size-9 items-center justify-center rounded-md border border-border text-muted-foreground transition-colors hover:bg-secondary hover:text-foreground"
          aria-label={`${leakScenarios} leak scenarios in dataset`}
          title="Leak scenarios in simulation dataset"
        >
          <Bell className="size-4" />
          <span className="absolute -right-1 -top-1 flex size-4 items-center justify-center rounded-full bg-destructive font-mono text-[9px] font-semibold text-primary-foreground">
            {leakScenarios}
          </span>
        </button>
      </div>
    </header>
  )
}
