const API_BASE =
  process.env.NEXT_PUBLIC_WORLDSIM_API_URL || 'http://127.0.0.1:8000'

export type DashboardSummary = {
  total_scenarios: number
  leak_scenarios: number
  healthy_scenarios: number
  leak_rate_percent: number
  average_leak_flow_lps: number
  average_pressure_m: number
}

export type ScenarioRecord = Record<string, unknown>

export type DashboardResponse = {
  summary: DashboardSummary
  location_distribution: Record<string, number>
  severity_distribution: Record<string, number>
  average_pressures: Record<string, number>
  recent_scenarios: ScenarioRecord[]
}

export type ForecastPoint = {
  timestamp: string
  predicted_demand_lps: number
  demand_multiplier: number
  pressure_J1_m: number
  pressure_J2_m: number
  pressure_J3_m: number
  pressure_J4_m: number
  flow_P1_lps: number
  flow_P2_lps: number
  flow_P3_lps: number
  flow_P4_lps: number
  flow_P5_lps: number
}

export type ForecastResponse = {
  forecast_hours: number
  unit_demand: string
  unit_pressure: string
  unit_flow: string
  data: ForecastPoint[]
}

export type ScenarioResponse = {
  total: number
  returned: number
  data: ScenarioRecord[]
}

export type SensorInput = {
  pressure_J1_m: number
  pressure_J2_m: number
  pressure_J3_m: number
  pressure_J4_m: number
  flow_P1_Lps: number
  flow_P2_Lps: number
  flow_P3_Lps: number
  flow_P4_Lps: number
  flow_P5_Lps: number
  demand_multiplier_J1: number
  demand_multiplier_J2: number
  demand_multiplier_J3: number
  demand_multiplier_J4: number
}

export type PredictionResponse = {
  success: boolean
  prediction: Record<string, unknown>
}

async function apiRequest<T>(
  endpoint: string,
  options?: RequestInit,
): Promise<T> {
  const response = await fetch(`${API_BASE}${endpoint}`, {
    cache: 'no-store',
    ...options,
    headers: {
      'Content-Type': 'application/json',
      ...options?.headers,
    },
  })

  if (!response.ok) {
    let message = `API error: ${response.status}`

    try {
      const body = await response.json()
      message = body.detail || message
    } catch {
      // Keep the default error message.
    }

    throw new Error(message)
  }

  return response.json()
}

export function fetchDashboardData(): Promise<DashboardResponse> {
  return apiRequest<DashboardResponse>('/dashboard')
}

export function fetchForecastData(): Promise<ForecastResponse> {
  return apiRequest<ForecastResponse>('/forecast')
}

export function fetchScenarioData(
  limit = 100,
): Promise<ScenarioResponse> {
  return apiRequest<ScenarioResponse>(`/scenarios?limit=${limit}`)
}

export function submitLeakPrediction(
  sensorData: SensorInput,
): Promise<PredictionResponse> {
  return apiRequest<PredictionResponse>('/predict', {
    method: 'POST',
    body: JSON.stringify(sensorData),
  })
}