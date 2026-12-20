// All values in this file are synthetic demonstration data.

export type HealthStatus = 'healthy' | 'warning' | 'critical'

export type Junction = {
  id: string
  x: number
  z: number
  zone: string
  pressure: number
  flow: number
  demand: number
  health: number
  status: HealthStatus
}

export type Pipe = {
  id: string
  from: [number, number]
  to: [number, number]
  fromId: string
  toId: string
  diameter: number
  status: HealthStatus
}

export const GRID = [-6, -2, 2, 6]
export const BLOCK_CENTERS = [-4, 0, 4]
export const RESERVOIR = { id: 'R-01', x: -8.2, z: -8.2, level: 78 }
export const LEAK_ID = 'J-11'

const ZONES = ['North', 'North', 'Central', 'East']
const WARNING_IDS = new Set(['J-07', 'J-15'])

function seeded(i: number) {
  const s = Math.sin(i * 12.9898 + 78.233) * 43758.5453
  return s - Math.floor(s)
}

export const junctions: Junction[] = GRID.flatMap((z, row) =>
  GRID.map((x, col) => {
    const idx = row * 4 + col
    const id = `J-${String(idx + 1).padStart(2, '0')}`
    const hops = row + col
    const noise = seeded(idx)
    let pressure = 64 - hops * 2.4 + noise * 2
    let health = 92 + noise * 7
    let status: HealthStatus = 'healthy'
    if (id === LEAK_ID) {
      pressure = 38.4
      health = 41
      status = 'critical'
    } else if (WARNING_IDS.has(id)) {
      pressure -= 7.5
      health = 72 + noise * 6
      status = 'warning'
    }
    return {
      id,
      x,
      z,
      zone: `${ZONES[row]}-${col + 1}`,
      pressure: Number(pressure.toFixed(1)),
      flow: Number((42 - hops * 3.6 + noise * 4).toFixed(1)),
      demand: Number((18 + noise * 14).toFixed(1)),
      health: Math.round(health),
      status,
    }
  }),
)

const junctionAt = (x: number, z: number) =>
  junctions.find((j) => j.x === x && j.z === z)!

function pipeStatus(a: Junction, b: Junction): HealthStatus {
  if (a.status === 'critical' || b.status === 'critical') return 'critical'
  if (a.status === 'warning' || b.status === 'warning') return 'warning'
  return 'healthy'
}

const gridPipes: Pipe[] = []
GRID.forEach((z, row) =>
  GRID.forEach((x, col) => {
    const a = junctionAt(x, z)
    if (col < 3) {
      const b = junctionAt(GRID[col + 1], z)
      gridPipes.push({
        id: `P-${a.id.slice(2)}${b.id.slice(2)}`,
        from: [a.x, a.z],
        to: [b.x, b.z],
        fromId: a.id,
        toId: b.id,
        diameter: row === 0 ? 0.12 : 0.09,
        status: pipeStatus(a, b),
      })
    }
    if (row < 3) {
      const b = junctionAt(x, GRID[row + 1])
      gridPipes.push({
        id: `P-${a.id.slice(2)}${b.id.slice(2)}`,
        from: [a.x, a.z],
        to: [b.x, b.z],
        fromId: a.id,
        toId: b.id,
        diameter: col === 0 ? 0.12 : 0.09,
        status: pipeStatus(a, b),
      })
    }
  }),
)

export const pipes: Pipe[] = [
  {
    id: 'P-MAIN',
    from: [RESERVOIR.x, RESERVOIR.z],
    to: [-6, -6],
    fromId: RESERVOIR.id,
    toId: 'J-01',
    diameter: 0.16,
    status: 'healthy',
  },
  ...gridPipes,
]

export type Incident = {
  id: string
  title: string
  junction: string
  severity: 'critical' | 'warning' | 'info'
  status: 'open' | 'investigating' | 'resolved'
  minutesAgo: number
  detail: string
  confidence?: number
}

export const incidents: Incident[] = [
  {
    id: 'INC-2041',
    title: 'Suspected leak — pressure collapse',
    junction: 'J-11',
    severity: 'critical',
    status: 'investigating',
    minutesAgo: 4,
    detail: 'Pressure −24.6% vs. baseline. Mass-balance deficit of 3.8 L/s across zone Central-3.',
    confidence: 94,
  },
  {
    id: 'INC-2040',
    title: 'Low pressure downstream',
    junction: 'J-07',
    severity: 'warning',
    status: 'open',
    minutesAgo: 11,
    detail: 'Pressure below 50 m threshold for 9 min. Likely propagation from INC-2041.',
    confidence: 81,
  },
  {
    id: 'INC-2038',
    title: 'Flow anomaly detected',
    junction: 'J-15',
    severity: 'warning',
    status: 'open',
    minutesAgo: 23,
    detail: 'Night-flow residual exceeds forecast band by 2.1σ.',
    confidence: 67,
  },
  {
    id: 'INC-2035',
    title: 'Valve V-12 actuation complete',
    junction: 'J-06',
    severity: 'info',
    status: 'resolved',
    minutesAgo: 48,
    detail: 'Scheduled isolation test. Valve returned to 100% open.',
  },
  {
    id: 'INC-2031',
    title: 'Sensor S-03 recalibrated',
    junction: 'J-03',
    severity: 'info',
    status: 'resolved',
    minutesAgo: 96,
    detail: 'Drift correction of +0.4 m applied to pressure transducer.',
  },
]

export const pressureAlerts = [
  { junction: 'J-11', value: 38.4, threshold: 50, delta: -24.6 },
  { junction: 'J-07', value: 47.9, threshold: 50, delta: -9.8 },
  { junction: 'J-15', value: 46.2, threshold: 50, delta: -8.1 },
  { junction: 'J-12', value: 51.3, threshold: 50, delta: -3.2 },
]

export const activityLog = [
  { time: '14:32:08', text: 'GNN localiser ranked J-11 as top leak candidate', kind: 'ai' },
  { time: '14:31:44', text: 'Crew Delta-4 dispatched to Central-3', kind: 'ops' },
  { time: '14:28:17', text: 'Anomaly score crossed 0.85 threshold', kind: 'alert' },
  { time: '14:20:02', text: 'Demand model retrained (MAPE 3.2%)', kind: 'ai' },
  { time: '14:05:51', text: 'Reservoir R-01 inflow pump P2 online', kind: 'ops' },
  { time: '13:47:30', text: 'Hydraulic solver converged in 41 iterations', kind: 'system' },
] as const

const leakStart = 19

export const pressureTrend24h = Array.from({ length: 24 }, (_, h) => {
  const diurnal = Math.sin(((h - 6) / 24) * Math.PI * 2) * -3.2
  const base = 56 + diurnal + seeded(h + 40) * 1.2
  const drop = h >= leakStart ? (h - leakStart + 1) * 2.1 : 0
  return {
    label: `${String(h).padStart(2, '0')}:00`,
    network: Number(base.toFixed(1)),
    central: Number((base - 1.5 - drop * 1.6).toFixed(1)),
  }
})

export const pressureTrend7d = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'].map((d, i) => ({
  label: d,
  network: Number((55.6 + seeded(i + 90) * 1.8).toFixed(1)),
  central: Number((54.4 + seeded(i + 120) * 1.6 - (i === 6 ? 6.2 : 0)).toFixed(1)),
}))

export const demandForecast = Array.from({ length: 24 }, (_, h) => {
  const morning = Math.exp(-((h - 7.5) ** 2) / 4) * 210
  const evening = Math.exp(-((h - 19) ** 2) / 5) * 170
  const forecast = 120 + morning + evening
  const isPast = h <= 14
  return {
    label: `${String(h).padStart(2, '0')}h`,
    forecast: Math.round(forecast),
    actual: isPast ? Math.round(forecast * (0.95 + seeded(h + 7) * 0.1)) : null,
    band: [Math.round(forecast * 0.9), Math.round(forecast * 1.1)] as [number, number],
  }
})

export const hydraulicPerformance = [
  { zone: 'North-1', efficiency: 96, headLoss: 1.8 },
  { zone: 'North-2', efficiency: 94, headLoss: 2.1 },
  { zone: 'Central', efficiency: 78, headLoss: 4.6 },
  { zone: 'East', efficiency: 89, headLoss: 2.9 },
  { zone: 'South', efficiency: 92, headLoss: 2.4 },
]

export const leakActivity = Array.from({ length: 24 }, (_, h) => {
  const base = 0.12 + seeded(h + 300) * 0.22
  const score = h >= leakStart ? Math.min(0.98, 0.62 + (h - leakStart) * 0.08) : base
  return { label: `${String(h).padStart(2, '0')}h`, score: Number(score.toFixed(2)) }
})

export const LEAK_THRESHOLD = 0.6

export const flowBalance = Array.from({ length: 24 }, (_, h) => {
  const demand = demandForecast[h].forecast
  const consumption = demand * (0.97 + seeded(h + 500) * 0.04)
  const loss = h >= leakStart ? 6 + (h - leakStart) * 4.2 : 3 + seeded(h + 520) * 2.5
  return {
    label: `${String(h).padStart(2, '0')}h`,
    inflow: Math.round(consumption + loss),
    consumption: Math.round(consumption),
    loss: Number(loss.toFixed(1)),
  }
})

export const PRESSURE_MIN = 50
