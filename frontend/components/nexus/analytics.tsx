
'use client'

import { useState } from 'react'
import {
  Bar,
  CartesianGrid,
  ComposedChart,
  Line,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts'
import type {
  DashboardResponse,
  ForecastPoint,
  ForecastResponse,
} from '@/lib/worldsim-api'
import { cn } from '@/lib/utils'
import { PanelHeader } from './panel'

const AXIS = {
  stroke: 'var(--muted-foreground)',
  fontSize: 10,
  fontFamily: 'var(--font-mono)',
  tickLine: false,
  axisLine: false,
  tickMargin: 8,
} as const

const GRID_PROPS = {
  stroke: 'var(--border)',
  strokeDasharray: '2 4',
  vertical: false,
} as const

const CHART_MARGIN = { top: 8, right: 8, left: -14, bottom: 0 }

type SeriesDef = {
  key: string
  label: string
  color: string
}

type Stat = {
  label: string
  value: string
  unit?: string
}

function ChartTooltip({
  active,
  payload,
  label,
  unit,
}: {
  active?: boolean
  payload?: Array<{
    name?: string
    value?: string | number
    color?: string
    dataKey?: string
  }>
  label?: string
  unit: string
}) {
  if (!active || !payload?.length) return null

  const rows = payload.filter(
    (p) => p.value !== null && p.value !== undefined,
  )

  if (!rows.length) return null

  return (
    <div className="min-w-36 rounded-md border border-border bg-popover px-3 py-2 shadow-xl">
      <p className="mb-1.5 font-mono text-[10px] uppercase tracking-wider text-muted-foreground">
        {label}
      </p>

      <div className="flex flex-col gap-1">
        {rows.map((p) => (
          <div
            key={String(p.dataKey)}
            className="flex items-center gap-2 text-xs"
          >
            <span
              className="size-2 rounded-sm"
              style={{ background: p.color }}
            />
            <span className="text-muted-foreground">{p.name}</span>
            <span className="ml-auto font-mono tabular-nums text-foreground">
              {typeof p.value === 'number'
                ? p.value.toFixed(2)
                : p.value}
              <span className="ml-0.5 text-muted-foreground">
                {unit}
              </span>
            </span>
          </div>
        ))}
      </div>
    </div>
  )
}

function useHidden() {
  const [hidden, setHidden] = useState<Set<string>>(new Set())

  const toggle = (key: string) => {
    setHidden((previous) => {
      const next = new Set(previous)

      if (next.has(key)) next.delete(key)
      else next.add(key)

      return next
    })
  }

  return [hidden, toggle] as const
}

function Legend({
  series,
  hidden,
  onToggle,
}: {
  series: SeriesDef[]
  hidden: Set<string>
  onToggle: (key: string) => void
}) {
  return (
    <ul className="flex flex-wrap items-center gap-1" aria-label="Chart series">
      {series.map((item) => {
        const off = hidden.has(item.key)

        return (
          <li key={item.key}>
            <button
              type="button"
              onClick={() => onToggle(item.key)}
              aria-pressed={!off}
              className={cn(
                'flex items-center gap-1.5 rounded px-1.5 py-1 text-[11px] transition-colors hover:bg-secondary',
                off
                  ? 'text-muted-foreground/50'
                  : 'text-muted-foreground',
              )}
            >
              <span
                className="h-0 w-3.5"
                style={{
                  borderTop: `2px solid ${item.color}`,
                  opacity: off ? 0.3 : 1,
                }}
              />
              {item.label}
            </button>
          </li>
        )
      })}
    </ul>
  )
}

function ChartCard({
  category,
  accent,
  title,
  description,
  stats,
  legend,
  children,
}: {
  category: string
  accent: string
  title: string
  description: string
  stats: Stat[]
  legend: React.ReactNode
  children: React.ReactNode
}) {
  return (
    <article className="panel flex flex-col">
      <PanelHeader
        eyebrow={
          <span className="flex items-center gap-1.5">
            <span
              className="size-1.5 rounded-full"
              style={{ background: accent }}
            />
            {category}
          </span>
        }
        title={title}
        description={description}
      />

      <dl className="grid grid-cols-3 border-b border-border">
        {stats.map((stat, index) => (
          <div
            key={stat.label}
            className={cn(
              'flex flex-col gap-1 px-5 py-3',
              index > 0 && 'border-l border-border',
            )}
          >
            <dt className="text-[11px] text-muted-foreground">
              {stat.label}
            </dt>
            <dd className="font-mono text-base font-medium tabular-nums">
              {stat.value}
              {stat.unit && (
                <span className="ml-1 text-xs font-normal text-muted-foreground">
                  {stat.unit}
                </span>
              )}
            </dd>
          </div>
        ))}
      </dl>

      <div className="flex flex-col gap-2 px-3 pb-4 pt-3">
        <div className="px-2">{legend}</div>
        <div className="h-56">{children}</div>
      </div>
    </article>
  )
}

const PRESSURE_SERIES: SeriesDef[] = [
  { key: 'j1', label: 'J1', color: 'var(--chart-pressure)' },
  { key: 'j2', label: 'J2', color: 'var(--chart-leak)' },
  { key: 'j3', label: 'J3', color: 'var(--chart-demand)' },
  { key: 'j4', label: 'J4', color: 'var(--chart-flow)' },
]

function PressureChart({ data }: { data: ForecastPoint[] }) {
  const [hidden, toggle] = useHidden()

  const chartData = data.map((point) => ({
    label: point.timestamp.slice(11, 16),
    j1: point.pressure_J1_m,
    j2: point.pressure_J2_m,
    j3: point.pressure_J3_m,
    j4: point.pressure_J4_m,
  }))

  const latest = chartData[chartData.length - 1]

  const pressures = latest
    ? [latest.j1, latest.j2, latest.j3, latest.j4]
    : []

  const average =
    pressures.reduce((sum, value) => sum + value, 0) /
    (pressures.length || 1)

  const min = Math.min(...pressures)
  const max = Math.max(...pressures)

  const allValues = chartData.flatMap((point) => [
    point.j1,
    point.j2,
    point.j3,
    point.j4,
  ])

  const chartMin = Math.floor(Math.min(...allValues) - 1)
  const chartMax = Math.ceil(Math.max(...allValues) + 1)

  return (
    <ChartCard
      category="Hydraulics"
      accent="var(--chart-pressure)"
      title="Junction pressure"
      description="Forecast hydraulic pressure across all four network junctions"
      stats={[
        { label: 'Average', value: average.toFixed(2), unit: 'm' },
        { label: 'Minimum', value: min.toFixed(2), unit: 'm' },
        { label: 'Maximum', value: max.toFixed(2), unit: 'm' },
      ]}
      legend={
        <Legend
          series={PRESSURE_SERIES}
          hidden={hidden}
          onToggle={toggle}
        />
      }
    >
      <ResponsiveContainer width="100%" height="100%">
        <ComposedChart data={chartData} margin={CHART_MARGIN}>
          <CartesianGrid {...GRID_PROPS} />
          <XAxis dataKey="label" {...AXIS} interval={5} />
          <YAxis
            {...AXIS}
            domain={[chartMin, chartMax]}
            unit=" m"
            width={58}
          />
          <Tooltip content={<ChartTooltip unit="m" />} />

          {PRESSURE_SERIES.map((series) =>
            hidden.has(series.key) ? null : (
              <Line
                key={series.key}
                type="monotone"
                dataKey={series.key}
                name={series.label}
                stroke={series.color}
                strokeWidth={2}
                dot={false}
                activeDot={{ r: 3.5, strokeWidth: 0 }}
              />
            ),
          )}
        </ComposedChart>
      </ResponsiveContainer>
    </ChartCard>
  )
}

function DemandChart({ data }: { data: ForecastPoint[] }) {
  const [hidden, toggle] = useHidden()

  const chartData = data.map((point) => ({
    label: point.timestamp.slice(11, 16),
    demand: point.predicted_demand_lps,
  }))

  const values = chartData.map((point) => point.demand)

  const peak = Math.max(...values)
  const average =
    values.reduce((sum, value) => sum + value, 0) /
    (values.length || 1)

  const peakPoint = chartData.find((point) => point.demand === peak)
  const latest = chartData[chartData.length - 1]

  const series = [
    {
      key: 'demand',
      label: 'Predicted demand',
      color: 'var(--chart-demand)',
    },
  ]

  return (
    <ChartCard
      category="Demand"
      accent="var(--chart-demand)"
      title="Demand forecast"
      description="Saved 24-hour hydraulic demand simulation"
      stats={[
        {
          label: 'Final hour',
          value: latest?.demand.toFixed(2) ?? '—',
          unit: 'L/s',
        },
        { label: 'Peak demand', value: peak.toFixed(2), unit: 'L/s' },
        { label: 'Average', value: average.toFixed(2), unit: 'L/s' },
      ]}
      legend={
        <Legend series={series} hidden={hidden} onToggle={toggle} />
      }
    >
      <ResponsiveContainer width="100%" height="100%">
        <ComposedChart data={chartData} margin={CHART_MARGIN}>
          <CartesianGrid {...GRID_PROPS} />
          <XAxis dataKey="label" {...AXIS} interval={5} />
          <YAxis {...AXIS} width={52} />
          <Tooltip content={<ChartTooltip unit="L/s" />} />

          {!hidden.has('demand') && (
            <Line
              type="monotone"
              dataKey="demand"
              name="Predicted demand"
              stroke="var(--chart-demand)"
              strokeWidth={2.25}
              dot={false}
              activeDot={{ r: 3.5, strokeWidth: 0 }}
            />
          )}
        </ComposedChart>
      </ResponsiveContainer>

      <p className="px-2 text-[10px] text-muted-foreground">
        Peak occurs at {peakPoint?.label ?? '—'}.
      </p>
    </ChartCard>
  )
}

const FLOW_SERIES: SeriesDef[] = [
  { key: 'p1', label: 'P1', color: 'var(--chart-flow)' },
  { key: 'p2', label: 'P2', color: 'var(--chart-pressure)' },
  { key: 'p3', label: 'P3', color: 'var(--chart-demand)' },
  { key: 'p4', label: 'P4', color: 'var(--chart-leak)' },
  { key: 'p5', label: 'P5', color: 'var(--muted-foreground)' },
]

function FlowChart({ data }: { data: ForecastPoint[] }) {
  const [hidden, toggle] = useHidden()

  const chartData = data.map((point) => ({
    label: point.timestamp.slice(11, 16),
    p1: point.flow_P1_lps,
    p2: point.flow_P2_lps,
    p3: point.flow_P3_lps,
    p4: point.flow_P4_lps,
    p5: point.flow_P5_lps,
  }))

  const latest = chartData[chartData.length - 1]

  return (
    <ChartCard
      category="Network flow"
      accent="var(--chart-flow)"
      title="Pipe flow analysis"
      description="Simulated flow rate across the five network pipes"
      stats={[
        { label: 'P1 flow', value: latest?.p1.toFixed(2) ?? '—', unit: 'L/s' },
        { label: 'P2 flow', value: latest?.p2.toFixed(2) ?? '—', unit: 'L/s' },
        { label: 'P3 flow', value: latest?.p3.toFixed(2) ?? '—', unit: 'L/s' },
      ]}
      legend={
        <Legend
          series={FLOW_SERIES}
          hidden={hidden}
          onToggle={toggle}
        />
      }
    >
      <ResponsiveContainer width="100%" height="100%">
        <ComposedChart data={chartData} margin={CHART_MARGIN}>
          <CartesianGrid {...GRID_PROPS} />
          <XAxis dataKey="label" {...AXIS} interval={5} />
          <YAxis {...AXIS} width={52} unit=" L/s" />
          <Tooltip content={<ChartTooltip unit="L/s" />} />

          {FLOW_SERIES.map((series) =>
            hidden.has(series.key) ? null : (
              <Line
                key={series.key}
                type="monotone"
                dataKey={series.key}
                name={series.label}
                stroke={series.color}
                strokeWidth={2}
                dot={false}
                activeDot={{ r: 3.5, strokeWidth: 0 }}
              />
            ),
          )}
        </ComposedChart>
      </ResponsiveContainer>
    </ChartCard>
  )
}

function LeakChart({ dashboard }: { dashboard: DashboardResponse }) {
  const locations = Object.entries(dashboard.location_distribution)
    .map(([location, count]) => ({ location, count }))
    .sort((a, b) => a.location.localeCompare(b.location))

  const severities = dashboard.severity_distribution

  const mostAffected = [...locations].sort(
    (a, b) => b.count - a.count,
  )[0]

  return (
    <ChartCard
      category="Leak detection"
      accent="var(--chart-leak)"
      title="Leak scenario distribution"
      description="Distribution of simulated leak scenarios by junction"
      stats={[
        {
          label: 'Leak scenarios',
          value: String(dashboard.summary.leak_scenarios),
        },
        {
          label: 'Healthy scenarios',
          value: String(dashboard.summary.healthy_scenarios),
        },
        {
          label: 'Most represented',
          value: mostAffected?.location ?? '—',
        },
      ]}
      legend={
        <div className="flex flex-wrap gap-3 text-[11px] text-muted-foreground">
          <span className="flex items-center gap-1.5">
            <span className="size-2 rounded-sm bg-[var(--chart-leak)]" />
            Leak scenarios
          </span>
        </div>
      }
    >
      <ResponsiveContainer width="100%" height="100%">
        <ComposedChart data={locations} margin={CHART_MARGIN}>
          <CartesianGrid {...GRID_PROPS} />
          <XAxis dataKey="location" {...AXIS} />
          <YAxis {...AXIS} allowDecimals={false} width={42} />
          <Tooltip content={<ChartTooltip unit=" scenarios" />} />

          <Bar
            dataKey="count"
            name="Leak scenarios"
            fill="var(--chart-leak)"
            fillOpacity={0.8}
            radius={[3, 3, 0, 0]}
            maxBarSize={42}
          />
        </ComposedChart>
      </ResponsiveContainer>

      <div className="flex flex-wrap gap-x-4 gap-y-1 px-2 text-[10px] text-muted-foreground">
        {Object.entries(severities).map(([severity, count]) => (
          <span key={severity}>
            {severity.replace('_', ' ')}: {count}
          </span>
        ))}
      </div>
    </ChartCard>
  )
}

export function Analytics({
  dashboard,
  forecast,
}: {
  dashboard: DashboardResponse
  forecast: ForecastResponse
}) {
  const forecastPoints = forecast.data
  const forecastDate = forecastPoints[0]?.timestamp.slice(0, 10)

  return (
    <section
      aria-labelledby="analytics-heading"
      className="flex flex-col gap-4"
    >
      <div className="flex flex-col gap-1">
        <h2
          id="analytics-heading"
          className="text-base font-semibold tracking-tight"
        >
          Network analytics
        </h2>

        <p className="text-sm text-muted-foreground">
          Hydraulic pressure, predicted demand, pipe flows and leak
          scenario distribution.
        </p>

        <p className="font-mono text-[10px] uppercase tracking-wider text-muted-foreground">
          Saved simulation forecast
          {forecastDate ? ` · ${forecastDate}` : ''}
          {' · '}
          {forecast.forecast_hours} hours
        </p>
      </div>

      {forecastPoints.length === 0 ? (
        <div className="panel p-5 text-sm text-muted-foreground">
          No forecast records are available.
        </div>
      ) : (
        <div className="grid grid-cols-1 gap-4 lg:grid-cols-2">
          <PressureChart data={forecastPoints} />
          <DemandChart data={forecastPoints} />
          <FlowChart data={forecastPoints} />
          <LeakChart dashboard={dashboard} />
        </div>
      )}
    </section>
  )
}
