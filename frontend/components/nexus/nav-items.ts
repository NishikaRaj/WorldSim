import {
  Box,
  Crosshair,
  Droplets,
  FlaskConical,
  LayoutDashboard,
  Rocket,
  Search,
  TrendingUp,
  type LucideIcon,
} from 'lucide-react'

export type ViewId =
  | 'command'
  | 'explorer'
  | 'demand'
  | 'detection'
  | 'localisation'
  | 'scenario'
  | 'investigation'
  | 'mission'

export type NavItem = {
  id: ViewId
  label: string
  icon: LucideIcon
  description: string
  badge?: string
}

export const NAV_ITEMS: NavItem[] = [
  {
    id: 'command',
    label: 'Command Centre',
    icon: LayoutDashboard,
    description: 'Unified real-time overview of the distribution network.',
  },
  {
    id: 'explorer',
    label: '3D Network Explorer',
    icon: Box,
    description: 'Full-screen digital twin with junction-level inspection.',
  },
  {
    id: 'demand',
    label: 'Demand Intelligence',
    icon: TrendingUp,
    description: 'LSTM-based consumption forecasting per district meter area.',
  },
  {
    id: 'detection',
    label: 'Leak Detection',
    icon: Droplets,
    description: 'Unsupervised anomaly scoring on pressure and flow residuals.',
    badge: '3',
  },
  {
    id: 'localisation',
    label: 'Leak Localisation',
    icon: Crosshair,
    description: 'Graph neural network ranking of candidate leak junctions.',
  },
  {
    id: 'scenario',
    label: 'Scenario Simulator',
    icon: FlaskConical,
    description: 'What-if hydraulic simulations: pump failures, demand surges, valve closures.',
  },
  {
    id: 'investigation',
    label: 'Leak Investigation',
    icon: Search,
    description: 'Evidence timeline and sensor traces for each incident.',
  },
  {
    id: 'mission',
    label: 'Mission Control',
    icon: Rocket,
    description: 'Field crew dispatch, work orders and repair tracking.',
  },
]
