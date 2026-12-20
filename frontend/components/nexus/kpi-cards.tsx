import { cn } from '@/lib/utils'
import type { DashboardSummary } from '@/lib/worldsim-api'

type KpiCardsProps = {
  summary: DashboardSummary
}

const TONE = {
  neutral: 'text-foreground bg-secondary',
  positive: 'text-success bg-success/10',
  warning: 'text-warning bg-warning/10',
  critical: 'text-destructive bg-destructive/10',
}

export function KpiCards({ summary }: KpiCardsProps) {
  const kpis = [
    {
      label: 'Average network pressure',
      value: summary.average_pressure_m.toFixed(2),
      unit: 'm',
      detail: 'Across 4 junctions',
      tag: 'HYDRAULIC',
      tone: 'neutral' as const,
      stroke: 'var(--chart-pressure)',
    },
    {
      label: 'Average leak flow',
      value: summary.average_leak_flow_lps.toFixed(3),
      unit: 'L/s',
      detail: 'Leak scenarios only',
      tag: 'SIMULATED',
      tone: 'warning' as const,
      stroke: 'var(--chart-flow)',
    },
    {
      label: 'Leak scenarios',
      value: summary.leak_scenarios.toLocaleString(),
      unit: '',
      detail: `${summary.leak_rate_percent.toFixed(1)}% of dataset`,
      tag: 'DETECTED LABELS',
      tone: 'critical' as const,
      stroke: 'var(--chart-leak)',
    },
    {
      label: 'Healthy scenarios',
      value: summary.healthy_scenarios.toLocaleString(),
      unit: '',
      detail: `${summary.total_scenarios.toLocaleString()} total scenarios`,
      tag: 'BASELINE',
      tone: 'positive' as const,
      stroke: 'var(--success)',
    },
  ]

  return (
    <section
      aria-label="Key performance indicators"
      className="panel grid grid-cols-1 divide-y divide-border overflow-hidden sm:grid-cols-2 sm:divide-y-0 xl:grid-cols-4 xl:divide-x"
    >
      {kpis.map((kpi, i) => (
        <article
          key={kpi.label}
          className={cn(
            'flex flex-col gap-3 px-5 pb-4 pt-4',
            i % 2 === 1 && 'sm:border-l sm:border-border xl:border-l-0',
            i >= 2 && 'sm:border-t sm:border-border xl:border-t-0',
          )}
        >
          <div className="flex items-center justify-between gap-2">
            <h3 className="text-xs font-medium text-muted-foreground">
              {kpi.label}
            </h3>
            <span
              className={cn(
                'rounded px-1.5 py-0.5 font-mono text-[10px] font-medium',
                TONE[kpi.tone],
              )}
            >
              {kpi.tag}
            </span>
          </div>

          <div className="flex items-baseline gap-1.5">
            <span className="font-mono text-3xl font-medium tracking-tight tabular-nums">
              {kpi.value}
            </span>
            <span className="text-sm text-muted-foreground">{kpi.unit}</span>
          </div>

          <div className="flex items-center gap-2">
            <span
              className="h-1.5 w-1.5 rounded-full"
              style={{ backgroundColor: kpi.stroke }}
            />
            <span className="text-[11px] text-muted-foreground">
              {kpi.detail}
            </span>
          </div>
        </article>
      ))}
    </section>
  )
}
