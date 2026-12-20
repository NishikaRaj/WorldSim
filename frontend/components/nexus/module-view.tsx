'use client'

import { useEffect, useMemo, useState } from 'react'
import {
  Activity,
  ArrowLeft,
  AlertTriangle,
  CheckCircle2,
  Clock3,
  Droplets,
  Gauge,
  MapPin,
  RefreshCw,
  Search,
  Send,
  ShieldCheck,
  TrendingUp,
  Waves,
} from 'lucide-react'

import type { NavItem } from './nav-items'

import {
  fetchDashboardData,
  fetchForecastData,
  fetchScenarioData,
  submitLeakPrediction,
  type DashboardResponse,
  type ForecastResponse,
  type ScenarioRecord,
  type SensorInput,
  type PredictionResponse,
} from '@/lib/worldsim-api'

type Props = {
  item: NavItem
  onBack: () => void
}

const DEFAULT_SENSOR_DATA: SensorInput = {
  pressure_J1_m: 89.781868,
  pressure_J2_m: 87.645363,
  pressure_J3_m: 84.582336,
  pressure_J4_m: 88.572495,
  flow_P1_Lps: 18,
  flow_P2_Lps: 6.339,
  flow_P3_Lps: 6.661,
  flow_P4_Lps: 2.339,
  flow_P5_Lps: 0.661,
  demand_multiplier_J1: 1,
  demand_multiplier_J2: 1,
  demand_multiplier_J3: 1,
  demand_multiplier_J4: 1,
}

function valueOf(record: ScenarioRecord, key: string): string {
  const value = record[key]
  return value === null || value === undefined || value === ''
    ? '—'
    : String(value)
}

function numberOf(record: ScenarioRecord, key: string): number {
  const value = Number(record[key])
  return Number.isFinite(value) ? value : 0
}

function formatNumber(value: number, digits = 2): string {
  return Number.isFinite(value) ? value.toFixed(digits) : '—'
}

function formatHour(timestamp: string): string {
  return timestamp.includes(' ')
    ? timestamp.split(' ')[1]?.slice(0, 5) || timestamp
    : timestamp.slice(11, 16) || timestamp
}

function PageHeading({
  eyebrow,
  title,
  description,
  icon: Icon,
}: {
  eyebrow: string
  title: string
  description: string
  icon: React.ElementType
}) {
  return (
    <div className="flex flex-col gap-3">
      <div className="flex items-center gap-2 font-mono text-[10px] uppercase tracking-[0.2em] text-primary">
        <Icon className="size-4" />
        {eyebrow}
      </div>
      <div>
        <h1 className="text-2xl font-semibold tracking-tight md:text-3xl">
          {title}
        </h1>
        <p className="mt-2 max-w-2xl text-sm leading-relaxed text-muted-foreground">
          {description}
        </p>
      </div>
    </div>
  )
}

function Metric({
  label,
  value,
  unit,
  icon: Icon,
  detail,
}: {
  label: string
  value: string
  unit?: string
  icon: React.ElementType
  detail?: string
}) {
  return (
    <section className="panel flex min-w-0 flex-col gap-3 p-4">
      <div className="flex items-center justify-between gap-2">
        <span className="text-xs text-muted-foreground">{label}</span>
        <Icon className="size-4 shrink-0 text-primary" />
      </div>
      <div className="flex items-baseline gap-1.5">
        <span className="text-2xl font-semibold tabular-nums">{value}</span>
        {unit && (
          <span className="text-xs text-muted-foreground">{unit}</span>
        )}
      </div>
      {detail && (
        <p className="text-[11px] text-muted-foreground">{detail}</p>
      )}
    </section>
  )
}

function Panel({
  title,
  subtitle,
  children,
}: {
  title: string
  subtitle?: string
  children: React.ReactNode
}) {
  return (
    <section className="panel min-w-0 p-4 md:p-5">
      <div className="mb-4">
        <h2 className="text-sm font-semibold">{title}</h2>
        {subtitle && (
          <p className="mt-1 text-xs text-muted-foreground">{subtitle}</p>
        )}
      </div>
      {children}
    </section>
  )
}

function EmptyState({ message }: { message: string }) {
  return (
    <div className="flex min-h-36 items-center justify-center rounded-lg border border-dashed border-border px-5 text-center text-sm text-muted-foreground">
      {message}
    </div>
  )
}

function DistributionBars({
  values,
  suffix = '',
}: {
  values: Record<string, number>
  suffix?: string
}) {
  const entries = Object.entries(values)
  const maximum = Math.max(1, ...entries.map(([, value]) => value))

  if (!entries.length) {
    return <EmptyState message="No distribution data available." />
  }

  return (
    <div className="space-y-4">
      {entries.map(([label, value]) => (
        <div key={label} className="space-y-1.5">
          <div className="flex justify-between gap-3 text-xs">
            <span className="font-medium">{label.replaceAll('_', ' ')}</span>
            <span className="font-mono text-muted-foreground">
              {formatNumber(value, 0)}{suffix}
            </span>
          </div>
          <div className="h-2 overflow-hidden rounded-full bg-secondary">
            <div
              className="h-full rounded-full bg-primary transition-all"
              style={{ width: `${(value / maximum) * 100}%` }}
            />
          </div>
        </div>
      ))}
    </div>
  )
}

function ForecastChart({
  forecast,
}: {
  forecast: ForecastResponse
}) {
  const points = forecast.data
  const maxDemand = Math.max(
    1,
    ...points.map((point) => point.predicted_demand_lps),
  )

  if (!points.length) {
    return <EmptyState message="No forecast records are available." />
  }

  return (
    <div>
      <div className="flex h-52 items-end gap-1.5 border-b border-border pb-2">
        {points.map((point, index) => (
          <div
            key={`${point.timestamp}-${index}`}
            className="group relative flex h-full min-w-0 flex-1 items-end"
            title={`${point.timestamp}: ${formatNumber(point.predicted_demand_lps)} L/s`}
          >
            <div
              className="w-full rounded-t-sm bg-primary/75 transition-colors group-hover:bg-primary"
              style={{
                height: `${Math.max(3, (point.predicted_demand_lps / maxDemand) * 100)}%`,
              }}
            />
          </div>
        ))}
      </div>
      <div className="mt-2 flex justify-between font-mono text-[9px] text-muted-foreground">
        <span>{formatHour(points[0].timestamp)}</span>
        <span>{formatHour(points[Math.floor(points.length / 2)].timestamp)}</span>
        <span>{formatHour(points[points.length - 1].timestamp)}</span>
      </div>
      <p className="mt-3 text-[11px] text-muted-foreground">
        Hourly predicted demand · L/s · {points.length} saved records
      </p>
    </div>
  )
}

function ForecastPressureChart({
  forecast,
}: {
  forecast: ForecastResponse
}) {
  const junctions = ['J1', 'J2', 'J3', 'J4'] as const
  const latest = forecast.data[forecast.data.length - 1]

  if (!latest) {
    return <EmptyState message="No pressure forecast is available." />
  }

  const values = junctions.map((junction) => ({
    junction,
    pressure: latest[`pressure_${junction}_m`],
  }))

  const maximum = Math.max(1, ...values.map((item) => item.pressure))

  return (
    <div className="space-y-4">
      {values.map(({ junction, pressure }) => (
        <div key={junction} className="space-y-1.5">
          <div className="flex justify-between text-xs">
            <span>{junction}</span>
            <span className="font-mono text-muted-foreground">
              {formatNumber(pressure)} m
            </span>
          </div>
          <div className="h-2 rounded-full bg-secondary">
            <div
              className="h-2 rounded-full bg-primary"
              style={{ width: `${(pressure / maximum) * 100}%` }}
            />
          </div>
        </div>
      ))}
      <p className="text-[11px] text-muted-foreground">
        Pressure at the final recorded forecast hour.
      </p>
    </div>
  )
}

function DemandModule({
  forecast,
}: {
  forecast: ForecastResponse | null
}) {
  const points = forecast?.data ?? []
  const demands = points.map((point) => point.predicted_demand_lps)
  const average = demands.length
    ? demands.reduce((sum, value) => sum + value, 0) / demands.length
    : 0
  const peak = demands.length ? Math.max(...demands) : 0
  const minimum = demands.length ? Math.min(...demands) : 0

  return (
    <div className="space-y-5">
      <PageHeading
        eyebrow="Hydraulic forecasting / 01"
        title="Demand Intelligence"
        description="Explore the saved 24-hour demand forecast and its corresponding hydraulic pressure conditions."
        icon={TrendingUp}
      />

      {!forecast ? (
        <EmptyState message="Forecast data could not be loaded. Check the backend connection." />
      ) : (
        <>
          <div className="grid gap-3 sm:grid-cols-2 xl:grid-cols-4">
            <Metric label="Forecast horizon" value={String(forecast.forecast_hours)} unit="hours" icon={Clock3} />
            <Metric label="Average demand" value={formatNumber(average)} unit="L/s" icon={Activity} />
            <Metric label="Peak demand" value={formatNumber(peak)} unit="L/s" icon={TrendingUp} />
            <Metric label="Minimum demand" value={formatNumber(minimum)} unit="L/s" icon={Waves} />
          </div>

          <div className="grid gap-5 xl:grid-cols-[1.5fr_1fr]">
            <Panel
              title="24-hour demand profile"
              subtitle="Recorded hydraulic forecast output"
            >
              <ForecastChart forecast={forecast} />
            </Panel>
            <Panel
              title="Junction pressure profile"
              subtitle="Pressure values at the final forecast hour"
            >
              <ForecastPressureChart forecast={forecast} />
            </Panel>
          </div>

          <Panel
            title="Hourly forecast records"
            subtitle="Saved forecast output, not a live prediction"
          >
            <div className="max-h-80 overflow-auto">
              <table className="w-full text-left text-xs">
                <thead className="sticky top-0 bg-card text-muted-foreground">
                  <tr>
                    <th className="p-2">Hour</th>
                    <th className="p-2">Demand (L/s)</th>
                    <th className="p-2">Multiplier</th>
                    <th className="p-2">J1 (m)</th>
                    <th className="p-2">J2 (m)</th>
                    <th className="p-2">J3 (m)</th>
                    <th className="p-2">J4 (m)</th>
                  </tr>
                </thead>
                <tbody>
                  {points.map((point, index) => (
                    <tr key={`${point.timestamp}-${index}`} className="border-t border-border">
                      <td className="p-2 font-mono">{formatHour(point.timestamp)}</td>
                      <td className="p-2 font-mono">{formatNumber(point.predicted_demand_lps, 3)}</td>
                      <td className="p-2 font-mono">{formatNumber(point.demand_multiplier, 3)}</td>
                      <td className="p-2 font-mono">{formatNumber(point.pressure_J1_m)}</td>
                      <td className="p-2 font-mono">{formatNumber(point.pressure_J2_m)}</td>
                      <td className="p-2 font-mono">{formatNumber(point.pressure_J3_m)}</td>
                      <td className="p-2 font-mono">{formatNumber(point.pressure_J4_m)}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </Panel>

          <p className="text-[11px] text-muted-foreground">
            Data provenance: saved forecast output from the project's hydraulic simulation pipeline.
            The timestamps belong to the stored dataset.
          </p>
        </>
      )}
    </div>
  )
}

function PredictionPanel() {
  const [sensorData, setSensorData] = useState<SensorInput>(DEFAULT_SENSOR_DATA)
  const [result, setResult] = useState<PredictionResponse | null>(null)
  const [error, setError] = useState<string | null>(null)
  const [submitting, setSubmitting] = useState(false)

  async function runPrediction() {
    setSubmitting(true)
    setError(null)
    setResult(null)

    try {
      const prediction = await submitLeakPrediction(sensorData)
      setResult(prediction)
    } catch (err) {
      setError(
        err instanceof Error ? err.message : 'Prediction request failed.',
      )
    } finally {
      setSubmitting(false)
    }
  }

  return (
    <Panel
      title="Run ML sensor assessment"
      subtitle="Edit the 13 model inputs and submit them to the trained leak detection and localisation models."
    >
      <div className="grid gap-5 lg:grid-cols-[1fr_0.8fr]">
        <div>
          <h3 className="mb-3 text-xs font-semibold uppercase tracking-wider text-muted-foreground">
            Sensor inputs
          </h3>
          <div className="grid grid-cols-2 gap-3 sm:grid-cols-3">
            {Object.entries(sensorData).map(([key, value]) => (
              <label key={key} className="min-w-0 space-y-1">
                <span className="block truncate text-[10px] text-muted-foreground">
                  {key.replaceAll('_', ' ')}
                </span>
                <input
                  type="number"
                  step="any"
                  value={value}
                  onChange={(event) => {
                    const nextValue = Number(event.target.value)
                    setSensorData((current) => ({
                      ...current,
                      [key]: nextValue,
                    }))
                  }}
                  className="w-full rounded-md border border-border bg-background px-2 py-2 font-mono text-xs outline-none focus:border-primary"
                />
              </label>
            ))}
          </div>

          <div className="mt-4 flex flex-wrap gap-2">
            <button
              type="button"
              onClick={() => {
                setSensorData(DEFAULT_SENSOR_DATA)
                setResult(null)
                setError(null)
              }}
              className="rounded-md border border-border px-3 py-2 text-xs transition-colors hover:bg-secondary"
            >
              Reset baseline
            </button>
            <button
              type="button"
              onClick={runPrediction}
              disabled={submitting}
              className="flex items-center gap-2 rounded-md bg-primary px-4 py-2 text-xs font-semibold text-primary-foreground transition-opacity hover:opacity-90 disabled:opacity-50"
            >
              {submitting ? (
                <RefreshCw className="size-3 animate-spin" />
              ) : (
                <Send className="size-3" />
              )}
              {submitting ? 'Analysing...' : 'Run prediction'}
            </button>
          </div>
        </div>

        <div className="rounded-lg border border-border bg-background/50 p-4">
          <div className="mb-3 flex items-center gap-2">
            <ShieldCheck className="size-4 text-primary" />
            <h3 className="text-xs font-semibold">Model response</h3>
          </div>

          {error && (
            <div className="rounded-md border border-destructive/30 bg-destructive/5 p-3 text-xs text-destructive">
              {error}
            </div>
          )}

          {!error && !result && (
            <div className="flex min-h-36 flex-col items-center justify-center gap-2 text-center text-xs text-muted-foreground">
              <Activity className="size-6 opacity-50" />
              Submit sensor values to view the model response.
            </div>
          )}

          {result && (
            <pre className="max-h-80 overflow-auto whitespace-pre-wrap break-words rounded-md bg-secondary/60 p-3 font-mono text-[11px] leading-relaxed">
              {JSON.stringify(result.prediction, null, 2)}
            </pre>
          )}

          <p className="mt-3 text-[10px] leading-relaxed text-muted-foreground">
            This is a model inference on the supplied sensor values. It is not
            a live sensor reading or a field-verified diagnosis.
          </p>
        </div>
      </div>
    </Panel>
  )
}

function LeakDetectionModule({
  dashboard,
}: {
  dashboard: DashboardResponse | null
}) {
  const summary = dashboard?.summary

  return (
    <div className="space-y-5">
      <PageHeading
        eyebrow="Anomaly analytics / 02"
        title="Leak Detection"
        description="Review leak and healthy scenarios from the generated hydraulic dataset, and run the trained ML model against sensor inputs."
        icon={Droplets}
      />

      {summary && (
        <div className="grid gap-3 sm:grid-cols-2 xl:grid-cols-4">
          <Metric label="Leak scenarios" value={String(summary.leak_scenarios)} icon={AlertTriangle} />
          <Metric label="Healthy scenarios" value={String(summary.healthy_scenarios)} icon={CheckCircle2} />
          <Metric label="Dataset leak share" value={formatNumber(summary.leak_rate_percent)} unit="%" icon={Activity} />
          <Metric label="Average leak flow" value={formatNumber(summary.average_leak_flow_lps, 3)} unit="L/s" icon={Waves} />
        </div>
      )}

      <div className="grid gap-5 lg:grid-cols-2">
        <Panel title="Leak severity distribution" subtitle="Recorded leak scenarios grouped by severity">
          {dashboard ? (
            <DistributionBars values={dashboard.severity_distribution} />
          ) : (
            <EmptyState message="Dashboard data is unavailable." />
          )}
        </Panel>
        <Panel title="Leak location distribution" subtitle="Recorded leak scenarios grouped by junction">
          {dashboard ? (
            <DistributionBars values={dashboard.location_distribution} />
          ) : (
            <EmptyState message="Dashboard data is unavailable." />
          )}
        </Panel>
      </div>

      <PredictionPanel />

      <p className="text-[11px] text-muted-foreground">
        Model evaluation and scenario records are based on a synthetic hydraulic
        network dataset. Results should not be interpreted as field-validated
        leak detection performance.
      </p>
    </div>
  )
}

function LocalisationModule({
  dashboard,
}: {
  dashboard: DashboardResponse | null
}) {
  return (
    <div className="space-y-5">
      <PageHeading
        eyebrow="Spatial incident analysis / 03"
        title="Leak Localisation"
        description="Inspect how leak scenarios are distributed across the four network junctions and review their average hydraulic pressure conditions."
        icon={MapPin}
      />

      {dashboard ? (
        <>
          <div className="grid gap-3 sm:grid-cols-2 xl:grid-cols-4">
            {Object.entries(dashboard.location_distribution).map(([junction, count]) => (
              <Metric
                key={junction}
                label={`${junction} leak scenarios`}
                value={String(count)}
                icon={MapPin}
                detail="Recorded dataset scenarios"
              />
            ))}
          </div>

          <div className="grid gap-5 lg:grid-cols-2">
            <Panel title="Leak location distribution" subtitle="Number of leak scenarios at each junction">
              <DistributionBars values={dashboard.location_distribution} />
            </Panel>
            <Panel title="Average junction pressure" subtitle="Mean pressure across the scenario dataset">
              <DistributionBars values={dashboard.average_pressures} suffix=" m" />
            </Panel>
          </div>

          <Panel title="Localisation model" subtitle="Use the ML assessment to obtain a predicted junction from sensor measurements">
            <PredictionPanel />
          </Panel>
        </>
      ) : (
        <EmptyState message="Localisation data could not be loaded. Check the backend connection." />
      )}

      <p className="text-[11px] text-muted-foreground">
        The displayed distribution describes the generated dataset. A model's
        predicted location is an inference, not a confirmed physical leak location.
      </p>
    </div>
  )
}

function ScenarioModule({
  scenarios,
}: {
  scenarios: ScenarioRecord[]
}) {
  const [labelFilter, setLabelFilter] = useState('all')
  const [locationFilter, setLocationFilter] = useState('all')

  const filtered = useMemo(() => {
    return scenarios.filter((scenario) => {
      const label = valueOf(scenario, 'label').toLowerCase()
      const location = valueOf(scenario, 'leak_location')

      return (
        (labelFilter === 'all' || label === labelFilter) &&
        (locationFilter === 'all' || location === locationFilter)
      )
    })
  }, [scenarios, labelFilter, locationFilter])

  const locations = Array.from(
    new Set(
      scenarios
        .map((scenario) => valueOf(scenario, 'leak_location'))
        .filter((value) => value !== '—'),
    ),
  )

  return (
    <div className="space-y-5">
      <PageHeading
        eyebrow="What-if dataset explorer / 04"
        title="Scenario Simulator"
        description="Browse and filter the hydraulic scenarios already generated by the simulation pipeline."
        icon={Activity}
      />

      <div className="grid gap-3 sm:grid-cols-3">
        <Metric label="Available scenarios" value={String(scenarios.length)} icon={Gauge} />
        <Metric label="Visible scenarios" value={String(filtered.length)} icon={Search} />
        <Metric label="Junctions represented" value={String(locations.length)} icon={MapPin} />
      </div>

      <Panel title="Scenario records" subtitle="Filter the stored dataset by scenario label and leak location">
        <div className="mb-4 flex flex-wrap gap-3">
          <label className="flex flex-col gap-1 text-[10px] text-muted-foreground">
            Scenario type
            <select
              value={labelFilter}
              onChange={(event) => setLabelFilter(event.target.value)}
              className="rounded-md border border-border bg-background px-3 py-2 text-xs text-foreground"
            >
              <option value="all">All scenarios</option>
              <option value="leak">Leak</option>
              <option value="healthy">Healthy</option>
            </select>
          </label>

          <label className="flex flex-col gap-1 text-[10px] text-muted-foreground">
            Junction
            <select
              value={locationFilter}
              onChange={(event) => setLocationFilter(event.target.value)}
              className="rounded-md border border-border bg-background px-3 py-2 text-xs text-foreground"
            >
              <option value="all">All junctions</option>
              {locations.map((location) => (
                <option key={location} value={location}>{location}</option>
              ))}
            </select>
          </label>
        </div>

        {filtered.length ? (
          <div className="max-h-[30rem] overflow-auto">
            <table className="w-full min-w-[650px] text-left text-xs">
              <thead className="sticky top-0 bg-card text-muted-foreground">
                <tr>
                  <th className="p-2">Scenario</th>
                  <th className="p-2">Type</th>
                  <th className="p-2">Location</th>
                  <th className="p-2">Severity</th>
                  <th className="p-2">Leak flow (L/s)</th>
                  <th className="p-2">Emitter</th>
                </tr>
              </thead>
              <tbody>
                {filtered.map((scenario, index) => (
                  <tr key={valueOf(scenario, 'scenario_id') === '—' ? index : valueOf(scenario, 'scenario_id')} className="border-t border-border">
                    <td className="p-2 font-mono">{valueOf(scenario, 'scenario_id')}</td>
                    <td className="p-2">{valueOf(scenario, 'label')}</td>
                    <td className="p-2">{valueOf(scenario, 'leak_location')}</td>
                    <td className="p-2">{valueOf(scenario, 'leak_severity')}</td>
                    <td className="p-2 font-mono">{formatNumber(numberOf(scenario, 'leak_flow_Lps'), 3)}</td>
                    <td className="p-2 font-mono">{valueOf(scenario, 'emitter_coefficient')}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        ) : (
          <EmptyState message="No scenarios match the selected filters." />
        )}
      </Panel>

      <p className="text-[11px] text-muted-foreground">
        This module explores existing simulation records. It does not run a new
        hydraulic simulation or change the network model.
      </p>
    </div>
  )
}

function InvestigationModule({
  scenarios,
}: {
  scenarios: ScenarioRecord[]
}) {
  const incidents = scenarios.filter(
    (scenario) => valueOf(scenario, 'label').toLowerCase() === 'leak',
  )
  const [selectedIndex, setSelectedIndex] = useState(0)
  const selected = incidents[selectedIndex]

  return (
    <div className="space-y-5">
      <PageHeading
        eyebrow="Incident evidence / 05"
        title="Leak Investigation"
        description="Review individual recorded leak scenarios and inspect the hydraulic measurements associated with each incident."
        icon={Search}
      />

      <div className="grid gap-3 sm:grid-cols-3">
        <Metric label="Loaded leak records" value={String(incidents.length)} icon={AlertTriangle} />
        <Metric label="Investigation view" value={selected ? 'Ready' : 'Empty'} icon={Search} />
        <Metric label="Evidence source" value="CSV" icon={ShieldCheck} detail="Generated scenario dataset" />
      </div>

      <div className="grid gap-5 xl:grid-cols-[0.85fr_1.15fr]">
        <Panel title="Incident records" subtitle="Select a recorded leak scenario">
          {incidents.length ? (
            <div className="max-h-[30rem] space-y-2 overflow-auto">
              {incidents.map((incident, index) => (
                <button
                  type="button"
                  key={valueOf(incident, 'scenario_id') === '—' ? index : valueOf(incident, 'scenario_id')}
                  onClick={() => setSelectedIndex(index)}
                  className={`w-full rounded-lg border p-3 text-left transition-colors ${
                    selectedIndex === index
                      ? 'border-primary/60 bg-primary/5'
                      : 'border-border hover:bg-secondary/50'
                  }`}
                >
                  <div className="flex items-center justify-between gap-2">
                    <span className="font-mono text-xs">
                      {valueOf(incident, 'scenario_id')}
                    </span>
                    <span className="text-[10px] uppercase text-muted-foreground">
                      {valueOf(incident, 'leak_severity')}
                    </span>
                  </div>
                  <p className="mt-2 text-xs text-muted-foreground">
                    {valueOf(incident, 'leak_location')} ·{' '}
                    {formatNumber(numberOf(incident, 'leak_flow_Lps'), 3)} L/s
                  </p>
                </button>
              ))}
            </div>
          ) : (
            <EmptyState message="No leak incidents were returned by the API." />
          )}
        </Panel>

        <Panel title="Incident evidence" subtitle="Measurements from the selected scenario record">
          {selected ? (
            <div className="space-y-4">
              <div className="rounded-lg border border-border bg-background/50 p-4">
                <p className="text-[10px] uppercase tracking-wider text-muted-foreground">
                  Selected scenario
                </p>
                <h3 className="mt-1 text-xl font-semibold">
                  {valueOf(selected, 'scenario_id')}
                </h3>
                <p className="mt-1 text-xs text-muted-foreground">
                  {valueOf(selected, 'leak_location')} · {valueOf(selected, 'leak_severity')}
                </p>
              </div>

              <div className="grid grid-cols-2 gap-3">
                <Metric label="Leak flow" value={formatNumber(numberOf(selected, 'leak_flow_Lps'), 3)} unit="L/s" icon={Droplets} />
                <Metric label="Emitter coefficient" value={valueOf(selected, 'emitter_coefficient')} icon={Activity} />
              </div>

              <div>
                <h3 className="mb-2 text-xs font-semibold">Recorded measurements</h3>
                <div className="max-h-64 overflow-auto rounded-lg border border-border">
                  {Object.entries(selected).map(([key, value]) => (
                    <div key={key} className="flex justify-between gap-3 border-b border-border px-3 py-2 text-xs last:border-0">
                      <span className="break-all text-muted-foreground">{key}</span>
                      <span className="break-all text-right font-mono">{String(value ?? '—')}</span>
                    </div>
                  ))}
                </div>
              </div>
            </div>
          ) : (
            <EmptyState message="Select an incident to inspect its evidence." />
          )}
        </Panel>
      </div>

      <p className="text-[11px] text-muted-foreground">
        Evidence is taken from stored scenario records. This is not a live
        telemetry timeline or an automatically verified incident report.
      </p>
    </div>
  )
}

function MissionModule({
  dashboard,
}: {
  dashboard: DashboardResponse | null
}) {
  const incidents = (dashboard?.recent_scenarios ?? []).filter(
    (scenario) => valueOf(scenario, 'label').toLowerCase() === 'leak',
  )

  const [statuses, setStatuses] = useState<Record<string, string>>({})

  const statusOptions = ['Unassigned', 'Assigned', 'In progress', 'Resolved']

  function updateStatus(id: string, status: string) {
    setStatuses((current) => ({
      ...current,
      [id]: status,
    }))
  }

  const counts = statusOptions.reduce<Record<string, number>>((result, status) => {
    result[status] = incidents.filter((incident, index) => {
      const id = valueOf(incident, 'scenario_id') === '—'
        ? String(index)
        : valueOf(incident, 'scenario_id')
      return (statuses[id] || 'Unassigned') === status
    }).length
    return result
  }, {})

  return (
    <div className="space-y-5">
      <PageHeading
        eyebrow="Response coordination / 06"
        title="Mission Control"
        description="Organise the recent simulated leak incidents into a simple local response-planning board."
        icon={Send}
      />

      <div className="grid gap-3 sm:grid-cols-2 xl:grid-cols-4">
        {statusOptions.map((status) => (
          <Metric
            key={status}
            label={status}
            value={String(counts[status] ?? 0)}
            icon={status === 'Resolved' ? CheckCircle2 : Clock3}
            detail="Recent incident records"
          />
        ))}
      </div>

      <Panel title="Incident response board" subtitle="Change a local planning status for each recent leak scenario">
        {incidents.length ? (
          <div className="space-y-3">
            {incidents.map((incident, index) => {
              const id = valueOf(incident, 'scenario_id') === '—'
                ? String(index)
                : valueOf(incident, 'scenario_id')
              const status = statuses[id] || 'Unassigned'

              return (
                <div
                  key={id}
                  className="flex flex-col justify-between gap-3 rounded-lg border border-border p-3 sm:flex-row sm:items-center"
                >
                  <div className="min-w-0">
                    <div className="flex items-center gap-2">
                      <AlertTriangle className="size-4 shrink-0 text-primary" />
                      <span className="font-mono text-xs font-semibold">{id}</span>
                    </div>
                    <p className="mt-1 text-xs text-muted-foreground">
                      {valueOf(incident, 'leak_location')} ·{' '}
                      {valueOf(incident, 'leak_severity')} ·{' '}
                      {formatNumber(numberOf(incident, 'leak_flow_Lps'), 3)} L/s
                    </p>
                  </div>

                  <label className="flex items-center gap-2 text-[10px] text-muted-foreground">
                    Planning status
                    <select
                      value={status}
                      onChange={(event) => updateStatus(id, event.target.value)}
                      className="rounded-md border border-border bg-background px-3 py-2 text-xs text-foreground"
                    >
                      {statusOptions.map((option) => (
                        <option key={option} value={option}>{option}</option>
                      ))}
                    </select>
                  </label>
                </div>
              )
            })}
          </div>
        ) : (
          <EmptyState message="No recent leak records are available for the response board." />
        )}
      </Panel>

      <p className="text-[11px] text-muted-foreground">
        Planning statuses are held in this browser session only. This prototype
        does not dispatch field crews, create work orders, or persist repair records.
      </p>
    </div>
  )
}

export function ModuleView({ item, onBack }: Props) {
  const [dashboard, setDashboard] = useState<DashboardResponse | null>(null)
  const [forecast, setForecast] = useState<ForecastResponse | null>(null)
  const [scenarios, setScenarios] = useState<ScenarioRecord[]>([])
  const [loading, setLoading] = useState(true)
  const [loadError, setLoadError] = useState<string | null>(null)

  useEffect(() => {
    let cancelled = false

    async function loadData() {
      setLoading(true)
      setLoadError(null)

      const results = await Promise.allSettled([
        fetchDashboardData(),
        fetchForecastData(),
        fetchScenarioData(100),
      ])

      if (cancelled) return

      const errors: string[] = []

      if (results[0].status === 'fulfilled') {
        setDashboard(results[0].value)
      } else {
        errors.push('Dashboard data')
      }

      if (results[1].status === 'fulfilled') {
        setForecast(results[1].value)
      } else {
        errors.push('Forecast data')
      }

      if (results[2].status === 'fulfilled') {
        setScenarios(results[2].value.data)
      } else {
        errors.push('Scenario records')
      }

      if (errors.length) {
        setLoadError(`Could not load: ${errors.join(', ')}. Check that the FastAPI backend is running.`)
      }

      setLoading(false)
    }

    loadData()

    return () => {
      cancelled = true
    }
  }, [])

  function renderModule() {
    switch (item.id) {
      case 'demand':
        return <DemandModule forecast={forecast} />

      case 'detection':
        return <LeakDetectionModule dashboard={dashboard} />

      case 'localisation':
        return <LocalisationModule dashboard={dashboard} />

      case 'scenario':
        return <ScenarioModule scenarios={scenarios} />

      case 'investigation':
        return <InvestigationModule scenarios={scenarios} />

      case 'mission':
        return <MissionModule dashboard={dashboard} />

      default:
        return (
          <EmptyState message="This module is not available." />
        )
    }
  }

  return (
    <div className="space-y-5">
      <div className="flex items-center justify-between gap-3">
        <button
          type="button"
          onClick={onBack}
          className="flex items-center gap-2 rounded-lg border border-border bg-secondary/50 px-3 py-2 text-xs transition-colors hover:border-primary/40 hover:text-primary"
        >
          <ArrowLeft className="size-3.5" />
          Back to Command Centre
        </button>

        <span className="font-mono text-[9px] uppercase tracking-widest text-muted-foreground">
          WORLDSIM NEXUS / MODULE
        </span>
      </div>

      {loadError && (
        <div className="rounded-lg border border-destructive/30 bg-destructive/5 px-4 py-3 text-xs text-destructive">
          {loadError}
        </div>
      )}

      {loading ? (
        <div className="panel flex min-h-64 flex-col items-center justify-center gap-3 p-8 text-sm text-muted-foreground">
          <RefreshCw className="size-5 animate-spin text-primary" />
          Loading module data...
        </div>
      ) : (
        renderModule()
      )}
    </div>
  )
}