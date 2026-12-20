'use client'

import dynamic from 'next/dynamic'
import { Layers, RotateCw, ScanEye, X } from 'lucide-react'
import { useState } from 'react'
import { junctions } from '@/lib/demo-data'
import { cn } from '@/lib/utils'
import type { SceneMode } from './city-scene'

const CityScene = dynamic(() => import('./city-scene'), {
  ssr: false,
  loading: () => (
    <div className="flex size-full items-center justify-center">
      <div className="flex flex-col items-center gap-3">
        <div className="size-8 animate-spin rounded-full border-2 border-primary/20 border-t-primary" />
        <span className="font-mono text-[11px] uppercase tracking-[0.2em] text-muted-foreground">
          Initialising digital twin
        </span>
      </div>
    </div>
  ),
})

type NetworkViewProps = {
  mode: SceneMode
  selectedId: string | null
  onSelect: (id: string | null) => void
  className?: string
}

const STATUS_STYLE = {
  healthy: 'text-success border-success/30 bg-success/10',
  warning: 'text-warning border-warning/30 bg-warning/10',
  critical: 'text-destructive border-destructive/30 bg-destructive/10',
}

export function NetworkView({ mode, selectedId, onSelect, className }: NetworkViewProps) {
  const [xray, setXray] = useState(false)
  const [autoRotate, setAutoRotate] = useState(false)
  const selected = junctions.find((j) => j.id === selectedId) ?? null

  return (
    <section
      aria-label="3D network visualisation"
      className={cn('panel relative overflow-hidden p-0', className)}
    >
      <div className="absolute inset-0">
        <CityScene
          mode={mode}
          selectedId={selectedId}
          onSelect={onSelect}
          xray={xray}
          autoRotate={autoRotate}
        />
      </div>

      <div className="pointer-events-none absolute inset-x-0 top-0 flex flex-wrap items-start justify-between gap-3 p-4">
        <div className="pointer-events-auto rounded-md border border-border bg-background/80 px-3 py-2 backdrop-blur-md">
          <div className="flex items-center gap-2">
            <span className="size-1.5 rounded-full bg-primary" />
            <h2 className="text-sm font-semibold">Live network twin</h2>
          </div>
          <p className="mt-0.5 font-mono text-[10px] uppercase tracking-[0.16em] text-muted-foreground">
            District 7 · Underground layer
          </p>
        </div>

        <div className="pointer-events-auto flex items-center gap-1 rounded-md border border-border bg-background/80 p-1 backdrop-blur-md">
          <SceneToggle active={xray} onClick={() => setXray((v) => !v)} icon={ScanEye} label="X-ray" />
          <SceneToggle
            active={autoRotate}
            onClick={() => setAutoRotate((v) => !v)}
            icon={RotateCw}
            label="Orbit"
          />
        </div>
      </div>

      <div className="pointer-events-none absolute inset-x-0 bottom-0 flex flex-wrap items-end justify-between gap-3 p-4">
        <ul
          aria-label="Legend"
          className="pointer-events-auto flex flex-wrap items-center gap-x-4 gap-y-1.5 rounded-md border border-border bg-background/80 px-3 py-2 font-mono text-[10px] uppercase tracking-[0.12em] text-muted-foreground backdrop-blur-md"
        >
          <li className="flex items-center gap-1.5">
            <span className="h-0.5 w-4 rounded-full bg-primary" /> Flow
          </li>
          <li className="flex items-center gap-1.5">
            <span className="size-2 rounded-full bg-success" /> Healthy
          </li>
          <li className="flex items-center gap-1.5">
            <span className="size-2 rounded-full bg-warning" /> Warning
          </li>
          <li className="flex items-center gap-1.5">
            <span className="size-2 rounded-full bg-destructive" /> Leak
          </li>
        </ul>

        {selected ? (
          <div className="pointer-events-auto w-full max-w-64 rounded-md border border-border bg-background/90 p-3 backdrop-blur-md sm:w-64">
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-2">
                <span className="font-mono text-sm font-semibold">{selected.id}</span>
                <span
                  className={cn(
                    'rounded border px-1.5 py-0.5 font-mono text-[9px] uppercase tracking-wider',
                    STATUS_STYLE[selected.status],
                  )}
                >
                  {selected.status}
                </span>
              </div>
              <button
                type="button"
                onClick={() => onSelect(null)}
                className="rounded p-1 text-muted-foreground hover:bg-secondary hover:text-foreground"
                aria-label="Clear selection"
              >
                <X className="size-3.5" />
              </button>
            </div>
            <p className="mt-0.5 text-xs text-muted-foreground">Zone {selected.zone}</p>
            <dl className="mt-3 grid grid-cols-3 gap-2 border-t border-border pt-3">
              <Metric label="Pressure" value={`${selected.pressure}`} unit="m" />
              <Metric label="Flow" value={`${selected.flow}`} unit="L/s" />
              <Metric label="Health" value={`${selected.health}`} unit="%" />
            </dl>
          </div>
        ) : (
          <div className="pointer-events-auto flex items-center gap-2 rounded-md border border-border bg-background/80 px-3 py-2 text-xs text-muted-foreground backdrop-blur-md">
            <Layers className="size-3.5 text-primary" />
            Click a junction to inspect · drag to orbit
          </div>
        )}
      </div>
    </section>
  )
}

function SceneToggle({
  active,
  onClick,
  icon: Icon,
  label,
}: {
  active: boolean
  onClick: () => void
  icon: typeof ScanEye
  label: string
}) {
  return (
    <button
      type="button"
      onClick={onClick}
      aria-pressed={active}
      className={cn(
        'flex items-center gap-1.5 rounded-md px-2.5 py-1.5 text-xs transition-colors',
        active ? 'bg-secondary text-foreground' : 'text-muted-foreground hover:bg-secondary hover:text-foreground',
      )}
    >
      <Icon className="size-3.5" />
      {label}
    </button>
  )
}

function Metric({ label, value, unit }: { label: string; value: string; unit: string }) {
  return (
    <div className="flex flex-col gap-0.5">
      <dt className="text-[10px] uppercase tracking-wider text-muted-foreground">{label}</dt>
      <dd className="font-mono text-sm tabular-nums">
        {value}
        <span className="ml-0.5 text-[10px] text-muted-foreground">{unit}</span>
      </dd>
    </div>
  )
}
