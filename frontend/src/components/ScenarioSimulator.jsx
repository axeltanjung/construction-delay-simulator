import { useState } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import { useMutation } from '@tanstack/react-query'
import { Card, SectionHeader, Button, Badge } from './ui'
import { api } from '../api'
import SimulationChart from './SimulationChart'
import { Sliders, CloudRain, Users, RefreshCw } from 'lucide-react'

export default function ScenarioSimulator({ tasks }) {
  const [workerOverrides, setWorkerOverrides] = useState({})
  const [weatherReduction, setWeatherReduction] = useState(0)
  const [result, setResult] = useState(null)

  const scenarioMutation = useMutation({
    mutationFn: api.runScenario,
    onSuccess: (data) => setResult(data),
  })

  const handleWorkerChange = (taskId, value) => {
    setWorkerOverrides(prev => {
      const next = { ...prev }
      if (value <= 0) delete next[taskId]
      else next[taskId] = value
      return next
    })
  }

  const runScenario = () => {
    scenarioMutation.mutate({
      worker_overrides: Object.keys(workerOverrides).length > 0 ? workerOverrides : null,
      weather_reduction: weatherReduction,
      n_runs: 1000,
    })
  }

  const resetScenario = () => {
    setWorkerOverrides({})
    setWeatherReduction(0)
    setResult(null)
  }

  const editableTasks = (tasks || []).filter(t =>
    ['high', 'medium'].includes(t.task_complexity)
  )

  return (
    <div className="space-y-6">
      <Card>
        <SectionHeader
          title="Scenario Simulator"
          subtitle="Adjust resources and conditions, then simulate impact"
          action={
            <div className="flex gap-2">
              <Button variant="ghost" size="sm" onClick={resetScenario}>
                <RefreshCw size={14} /> Reset
              </Button>
              <Button size="sm" onClick={runScenario} loading={scenarioMutation.isPending}>
                <Sliders size={14} /> Run Simulation
              </Button>
            </div>
          }
        />
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          <div>
            <div className="flex items-center gap-2 mb-3">
              <Users size={16} className="text-brand-600" />
              <h3 className="text-sm font-semibold text-surface-900">Worker Allocation</h3>
            </div>
            <div className="space-y-2 max-h-72 overflow-y-auto pr-2">
              {editableTasks.map(task => (
                <div key={task.task_id} className="flex items-center gap-3 p-2.5 rounded-xl bg-surface-50">
                  <div className="flex-1 min-w-0">
                    <p className="text-xs font-semibold text-surface-800 truncate">{task.task_name}</p>
                    <p className="text-[10px] text-surface-700/50">Current: {task.required_workers} workers</p>
                  </div>
                  <input
                    type="number"
                    min={0}
                    max={task.required_workers + 15}
                    value={workerOverrides[task.task_id] || task.required_workers}
                    onChange={(e) => handleWorkerChange(task.task_id, parseInt(e.target.value) || 0)}
                    className="w-16 h-8 text-center text-sm font-semibold border border-surface-200 rounded-lg focus:outline-none focus:ring-2 focus:ring-brand-500/30 focus:border-brand-400"
                  />
                </div>
              ))}
            </div>
          </div>
          <div>
            <div className="flex items-center gap-2 mb-3">
              <CloudRain size={16} className="text-brand-600" />
              <h3 className="text-sm font-semibold text-surface-900">Weather Mitigation</h3>
            </div>
            <div className="p-4 rounded-xl bg-surface-50">
              <p className="text-xs text-surface-700/60 mb-3">Reduce weather impact on project</p>
              <input
                type="range"
                min={0}
                max={100}
                value={weatherReduction * 100}
                onChange={(e) => setWeatherReduction(parseInt(e.target.value) / 100)}
                className="w-full h-2 bg-surface-200 rounded-full appearance-none cursor-pointer accent-brand-600"
              />
              <div className="flex justify-between text-xs text-surface-700/50 mt-2">
                <span>No mitigation</span>
                <span className="font-semibold text-brand-600">{Math.round(weatherReduction * 100)}% reduction</span>
                <span>Full mitigation</span>
              </div>
            </div>
            {Object.keys(workerOverrides).length > 0 && (
              <div className="mt-4 p-3 rounded-xl bg-brand-50 border border-brand-100">
                <p className="text-xs font-semibold text-brand-800">Active Changes:</p>
                <div className="mt-1 space-y-1">
                  {Object.entries(workerOverrides).map(([tid, val]) => {
                    const task = tasks.find(t => t.task_id === tid)
                    const diff = val - (task?.required_workers || 0)
                    if (diff === 0) return null
                    return (
                      <p key={tid} className="text-xs text-brand-700">
                        {task?.task_name}: {diff > 0 ? '+' : ''}{diff} workers
                      </p>
                    )
                  })}
                </div>
              </div>
            )}
          </div>
        </div>
      </Card>

      <AnimatePresence>
        {result && (
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -20 }}
            className="space-y-6"
          >
            <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
              <Card className={result.comparison.mean_change < 0 ? 'border-emerald-200 bg-emerald-50/30' : 'border-red-200 bg-red-50/30'}>
                <p className="text-xs text-surface-700/60 font-medium">Completion Change</p>
                <p className="text-2xl font-bold mt-1">
                  {result.comparison.mean_change > 0 ? '+' : ''}{result.comparison.mean_change}d
                </p>
                <p className="text-xs text-surface-700/50 mt-0.5">
                  {result.scenario_result.mean_completion}d vs {result.baseline_result.mean_completion}d baseline
                </p>
              </Card>
              <Card>
                <p className="text-xs text-surface-700/60 font-medium">P90 Change</p>
                <p className="text-2xl font-bold mt-1">
                  {result.comparison.p90_change > 0 ? '+' : ''}{result.comparison.p90_change}d
                </p>
                <p className="text-xs text-surface-700/50 mt-0.5">
                  New P90: {result.scenario_result.p90}d
                </p>
              </Card>
              <Card>
                <p className="text-xs text-surface-700/60 font-medium">Additional Cost</p>
                <p className="text-2xl font-bold mt-1">{result.comparison.additional_cost_formatted}</p>
                <p className="text-xs text-surface-700/50 mt-0.5">
                  Extra resource investment
                </p>
              </Card>
            </div>
            <SimulationChart data={result.scenario_result} baseline={result.baseline_result} />
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  )
}
