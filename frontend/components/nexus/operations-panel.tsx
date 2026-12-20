'use client'

import { ChevronRight, Cpu, MapPin, Radio, TriangleAlert, Wrench } from 'lucide-react'
import { useState } from 'react'
import {
  activityLog,
  incidents,
  junctions,
  pressureAlerts,
  type Incident,
} from '@/lib/demo-data'
import { cn } from '@/lib/utils'

type OperationsPanelProps = {
  selectedId: string | null
  onSelect: (id: string) => void
  className?: string
}

const SEVERITY = {
  critical: { dot: 'bg-destructive', text: 'text-destructive', border: 'border-destructive/40', bg: 'bg-destructive/10' },
  warning: { dot: 'bg-warning', text: 'text-warning', border: 'border-warning/40', bg: 'bg-warning/10' },
  info: { dot: 'bg-primary', text: 'text-primary', border: 'border-primary/30', bg: 'bg-primary/10' },
}

const TABS = [
  { id: 'junctions', label: 'Junctions' },
  { id: 'alerts', label: 'Pressure' },
  { id: 'activity', label: 'Activity' },
] as const

type TabId = (typeof TABS)[number]['id']

export function OperationsPanel({ selectedId, onSelect, className }: OperationsPanelProps) {
  const [tab, setTab] = useState<TabId>('junctions')

  return (
    <aside aria-label="Operations" className={cn('flex min-h-0 flex-col gap-4', className)}>
      <section className="panel flex min-h-0 flex-[1.15] flex-col">
        <header className="flex items-center justify-between border-b border-border px-5 py-3.5">
          <h2 className="text-sm font-semibold tracking-tight">Incident feed</h2>
          <span className="flex items-center gap-1.5 rounded bg-destructive/10 px-1.5 py-0.5 font-mono text-[10px] font-medium text-destructive">
            <span className="size-1.5 rounded-full bg-destructive" />
            {incidents.filter((i) => i.status !== 'resolved').length} open
          </span>
        </header>
        <ul className="scrollbar-thin flex min-h-0 flex-1 flex-col gap-2 overflow-y-auto p-3">
          {incidents.map((incident) => (
            <IncidentCard
              key={incident.id}
              incident={incident}
              active={incident.junction === selectedId}
              onSelect={() => onSelect(incident.junction)}
            />
          ))}
        </ul>
      </section>

      <section className="panel flex min-h-0 flex-1 flex-col">
        <div role="tablist" aria-label="Network status" className="flex gap-5 border-b border-border px-5">
          {TABS.map((t) => (
            <button
              key={t.id}
              role="tab"
              type="button"
              aria-selected={tab === t.id}
              onClick={() => setTab(t.id)}
              className={cn(
                '-mb-px border-b-2 py-3 text-xs font-medium transition-colors',
                tab === t.id
                  ? 'border-primary text-foreground'
                  : 'border-transparent text-muted-foreground hover:text-foreground',
              )}
            >
              {t.label}
            </button>
          ))}
        </div>
        <div role="tabpanel" className="scrollbar-thin min-h-0 flex-1 overflow-y-auto p-3">
          {tab === 'junctions' && <JunctionHealth selectedId={selectedId} onSelect={onSelect} />}
          {tab === 'alerts' && <PressureAlerts onSelect={onSelect} />}
          {tab === 'activity' && <ActivityLog />}
        </div>
      </section>
    </aside>
  )
}

function IncidentCard({
  incident,
  active,
  onSelect,
}: {
  incident: Incident
  active: boolean
  onSelect: () => void
}) {
  const s = SEVERITY[incident.severity]
  const resolved = incident.status === 'resolved'
  return (
    <li>
      <button
        type="button"
        onClick={onSelect}
        className={cn(
          'group w-full rounded-md border p-3 text-left transition-colors',
          active ? cn(s.border, s.bg) : 'border-transparent hover:border-border hover:bg-secondary',
          resolved && 'opacity-60 hover:opacity-100',
        )}
      >
        <div className="flex items-start gap-2.5">
          <span className="relative mt-1.5 flex size-2 shrink-0">
            {incident.severity === 'critical' && (
              <span className={cn('absolute inline-flex size-full rounded-full animate-pulse-ring', s.dot)} />
            )}
            <span className={cn('relative inline-flex size-2 rounded-full', s.dot)} />
          </span>
          <div className="min-w-0 flex-1">
            <div className="flex items-center justify-between gap-2">
              <span className="font-mono text-[10px] text-muted-foreground">{incident.id}</span>
              <span className="font-mono text-[10px] text-muted-foreground">{incident.minutesAgo}m ago</span>
            </div>
            <p className="mt-0.5 text-sm font-medium leading-snug text-pretty">{incident.title}</p>
            {active && <p className="mt-1.5 text-xs leading-relaxed text-muted-foreground">{incident.detail}</p>}
            <div className="mt-2 flex items-center gap-2">
              <span className="flex items-center gap-1 font-mono text-[10px] text-muted-foreground">
                <MapPin className="size-3" />
                {incident.junction}
              </span>
              <span
                className={cn(
                  'rounded px-1.5 py-0.5 font-mono text-[9px] uppercase tracking-wider',
                  resolved ? 'bg-muted text-muted-foreground' : cn(s.bg, s.text),
                )}
              >
                {incident.status}
              </span>
              {incident.confidence && (
                <span className="ml-auto font-mono text-[10px] text-muted-foreground">
                  AI {incident.confidence}%
                </span>
              )}
              <ChevronRight className="size-3.5 text-muted-foreground transition-transform group-hover:translate-x-0.5" />
            </div>
          </div>
        </div>
      </button>
    </li>
  )
}

function JunctionHealth({ selectedId, onSelect }: { selectedId: string | null; onSelect: (id: string) => void }) {
  const sorted = [...junctions].sort((a, b) => a.health - b.health).slice(0, 8)
  return (
    <ul className="flex flex-col gap-1">
      {sorted.map((j) => {
        const color = j.status === 'critical' ? 'bg-destructive' : j.status === 'warning' ? 'bg-warning' : 'bg-success'
        return (
          <li key={j.id}>
            <button
              type="button"
              onClick={() => onSelect(j.id)}
              className={cn(
                'flex w-full items-center gap-3 rounded-md px-2 py-1.5 text-left transition-colors hover:bg-secondary',
                selectedId === j.id && 'bg-accent',
              )}
            >
              <span className="w-10 font-mono text-xs">{j.id}</span>
              <div className="h-1.5 flex-1 overflow-hidden rounded-full bg-muted">
                <div className={cn('h-full rounded-full transition-all', color)} style={{ width: `${j.health}%` }} />
              </div>
              <span className="w-9 text-right font-mono text-xs tabular-nums text-muted-foreground">{j.health}%</span>
            </button>
          </li>
        )
      })}
    </ul>
  )
}

function PressureAlerts({ onSelect }: { onSelect: (id: string) => void }) {
  return (
    <ul className="flex flex-col gap-2">
      {pressureAlerts.map((a) => {
        const critical = a.value < 40
        const below = a.value < a.threshold
        return (
          <li key={a.junction}>
            <button
              type="button"
              onClick={() => onSelect(a.junction)}
              className="flex w-full items-center gap-3 rounded-md border border-border p-2.5 text-left transition-colors hover:bg-secondary"
            >
              <TriangleAlert
                className={cn('size-4 shrink-0', critical ? 'text-destructive' : below ? 'text-warning' : 'text-muted-foreground')}
              />
              <div className="flex-1">
                <p className="font-mono text-xs">{a.junction}</p>
                <p className="text-[11px] text-muted-foreground">Threshold {a.threshold} m</p>
              </div>
              <div className="text-right">
                <p className="font-mono text-sm tabular-nums">{a.value} m</p>
                <p className={cn('font-mono text-[10px]', critical ? 'text-destructive' : 'text-warning')}>{a.delta}%</p>
              </div>
            </button>
          </li>
        )
      })}
    </ul>
  )
}

const ACTIVITY_ICON = { ai: Cpu, ops: Wrench, alert: TriangleAlert, system: Radio }
const ACTIVITY_COLOR = {
  ai: 'text-primary',
  ops: 'text-success',
  alert: 'text-destructive',
  system: 'text-muted-foreground',
}

function ActivityLog() {
  return (
    <ol className="relative flex flex-col gap-3 pl-1">
      {activityLog.map((entry) => {
        const Icon = ACTIVITY_ICON[entry.kind]
        return (
          <li key={entry.time} className="flex gap-3">
            <Icon className={cn('mt-0.5 size-3.5 shrink-0', ACTIVITY_COLOR[entry.kind])} />
            <div className="min-w-0">
              <p className="text-xs leading-relaxed">{entry.text}</p>
              <time className="font-mono text-[10px] text-muted-foreground">{entry.time}</time>
            </div>
          </li>
        )
      })}
    </ol>
  )
}
