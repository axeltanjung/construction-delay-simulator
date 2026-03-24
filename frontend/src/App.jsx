import { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { motion, AnimatePresence } from 'framer-motion'
import { api } from './api'
import { MetricCard, Card, LoadingSkeleton, Badge, Button } from './components/ui'
import DAGVisualization from './components/DAGVisualization'
import SimulationChart from './components/SimulationChart'
import RiskPanel from './components/RiskPanel'
import ScenarioSimulator from './components/ScenarioSimulator'
import OptimizationPanel from './components/OptimizationPanel'
import {
  LayoutDashboard, GitBranch, BarChart3, AlertTriangle,
  Sliders, Zap, Clock, Users, Shield, Activity
} from 'lucide-react'

const TABS = [
  { id: 'dashboard', label: 'Dashboard', icon: LayoutDashboard },
  { id: 'graph', label: 'Task Graph', icon: GitBranch },
  { id: 'simulation', label: 'Simulation', icon: BarChart3 },
  { id: 'risk', label: 'Risk Analysis', icon: AlertTriangle },
  { id: 'scenario', label: 'Scenario Simulator', icon: Sliders },
  { id: 'optimize', label: 'Optimization', icon: Zap },
]

export default function App() {
  const [activeTab, setActiveTab] = useState('dashboard')

  const { data: overview, isLoading: loadingOverview } = useQuery({
    queryKey: ['overview'],
    queryFn: api.getOverview,
  })

  const { data: graphData, isLoading: loadingGraph } = useQuery({
    queryKey: ['graph'],
    queryFn: api.getGraph,
    enabled: ['dashboard', 'graph'].includes(activeTab),
  })

  const { data: simData, isLoading: loadingSim } = useQuery({
    queryKey: ['simulation'],
    queryFn: api.getSimulation,
    enabled: ['dashboard', 'simulation'].includes(activeTab),
  })

  const { data: predData, isLoading: loadingPred } = useQuery({
    queryKey: ['predictions'],
    queryFn: api.getPredictions,
    enabled: ['dashboard', 'risk'].includes(activeTab),
  })

  const { data: tasks } = useQuery({
    queryKey: ['tasks'],
    queryFn: api.getTasks,
  })

  const { data: bottlenecks } = useQuery({
    queryKey: ['bottlenecks'],
    queryFn: api.getBottlenecks,
    enabled: ['dashboard', 'graph'].includes(activeTab),
  })

  const riskColors = { low: 'green', medium: 'amber', high: 'red' }

  return (
    <div className="min-h-screen bg-surface-50">
      <header className="bg-white border-b border-surface-100 sticky top-0 z-40">
        <div className="max-w-[1440px] mx-auto px-6">
          <div className="flex items-center justify-between h-16">
            <div className="flex items-center gap-3">
              <div className="w-9 h-9 rounded-xl bg-brand-600 flex items-center justify-center">
                <Activity size={18} className="text-white" />
              </div>
              <div>
                <h1 className="text-base font-bold text-surface-900 leading-tight">Construction Delay Risk Simulator</h1>
                <p className="text-[11px] text-surface-700/50">ML-powered project risk intelligence</p>
              </div>
            </div>
            {overview && (
              <div className="flex items-center gap-3">
                <Badge label={`Risk: ${overview.risk_level.toUpperCase()}`} variant={overview.risk_level} />
                <span className="text-xs text-surface-700/50">{overview.total_tasks} tasks</span>
              </div>
            )}
          </div>
          <nav className="flex gap-1 -mb-px">
            {TABS.map(tab => (
              <button
                key={tab.id}
                onClick={() => setActiveTab(tab.id)}
                className={`flex items-center gap-2 px-4 py-3 text-sm font-medium border-b-2 transition-colors ${
                  activeTab === tab.id
                    ? 'border-brand-600 text-brand-600'
                    : 'border-transparent text-surface-700/50 hover:text-surface-700 hover:border-surface-200'
                }`}
              >
                <tab.icon size={15} />
                {tab.label}
              </button>
            ))}
          </nav>
        </div>
      </header>

      <main className="max-w-[1440px] mx-auto px-6 py-8">
        <AnimatePresence mode="wait">
          <motion.div
            key={activeTab}
            initial={{ opacity: 0, y: 8 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -8 }}
            transition={{ duration: 0.2 }}
          >
            {activeTab === 'dashboard' && (
              <div className="space-y-6">
                {loadingOverview ? (
                  <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
                    {[1,2,3,4].map(i => <Card key={i}><LoadingSkeleton rows={1} /></Card>)}
                  </div>
                ) : overview && (
                  <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
                    <MetricCard
                      label="Project Duration (Planned)"
                      value={`${overview.planned_duration} days`}
                      sub={`${overview.total_tasks} tasks | ${overview.critical_path_length} on critical path`}
                      icon={Clock}
                      color="brand"
                    />
                    <MetricCard
                      label="Risk Level"
                      value={overview.risk_level.charAt(0).toUpperCase() + overview.risk_level.slice(1)}
                      sub={`${overview.high_risk_tasks} high-risk tasks`}
                      icon={Shield}
                      color={riskColors[overview.risk_level]}
                    />
                    <MetricCard
                      label="Est. Completion (P50)"
                      value={`${overview.estimated_completion_p50} days`}
                      sub={`P90: ${overview.estimated_completion_p90}d | P95: ${overview.estimated_completion_p95}d`}
                      icon={BarChart3}
                      color="brand"
                    />
                    <MetricCard
                      label="Avg Delay Probability"
                      value={`${Math.round(overview.avg_delay_probability * 100)}%`}
                      sub={`${overview.available_workers || overview.resources?.available_workers || '-'} workers available`}
                      icon={Users}
                      color={overview.avg_delay_probability > 0.5 ? 'red' : 'amber'}
                    />
                  </div>
                )}

                {bottlenecks && (
                  <Card>
                    <h3 className="text-sm font-bold text-surface-900 mb-3">Top Bottleneck Tasks</h3>
                    <div className="grid grid-cols-1 sm:grid-cols-5 gap-3">
                      {bottlenecks.map((b, i) => (
                        <div key={b.task_id} className="p-3 rounded-xl bg-surface-50 text-center">
                          <p className="text-xs font-semibold text-surface-900">{b.task_name}</p>
                          <p className="text-lg font-bold text-brand-600 mt-1">{(b.bottleneck_score * 100).toFixed(0)}%</p>
                          <p className="text-[10px] text-surface-700/50">
                            {b.on_critical_path ? '🔴 Critical Path' : '⚪ Off-path'} | {b.downstream_tasks} downstream
                          </p>
                        </div>
                      ))}
                    </div>
                  </Card>
                )}

                {!loadingSim && simData && <SimulationChart data={simData} />}
              </div>
            )}

            {activeTab === 'graph' && (
              loadingGraph ? <Card><LoadingSkeleton rows={5} /></Card> : <DAGVisualization data={graphData} />
            )}

            {activeTab === 'simulation' && (
              loadingSim ? <Card><LoadingSkeleton rows={5} /></Card> : <SimulationChart data={simData} />
            )}

            {activeTab === 'risk' && (
              loadingPred ? <Card><LoadingSkeleton rows={5} /></Card> : (
                <RiskPanel
                  predictions={predData?.predictions}
                  featureImportance={predData?.feature_importance}
                />
              )
            )}

            {activeTab === 'scenario' && (
              <ScenarioSimulator tasks={tasks} />
            )}

            {activeTab === 'optimize' && <OptimizationPanel />}
          </motion.div>
        </AnimatePresence>
      </main>

      <footer className="border-t border-surface-100 bg-white mt-12">
        <div className="max-w-[1440px] mx-auto px-6 py-4 flex justify-between text-xs text-surface-700/40">
          <span>Construction Delay Risk Simulator v1.0</span>
          <span>ML + Monte Carlo + Causal Inference + Optimization</span>
        </div>
      </footer>
    </div>
  )
}
