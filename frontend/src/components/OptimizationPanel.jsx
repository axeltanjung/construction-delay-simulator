import { useState } from 'react'
import { useMutation } from '@tanstack/react-query'
import { motion, AnimatePresence } from 'framer-motion'
import { LineChart, Line, XAxis, YAxis, CartesianGrid, ResponsiveContainer, Tooltip as RTooltip, BarChart, Bar, Cell } from 'recharts'
import { Card, SectionHeader, Button, Badge } from './ui'
import { api } from '../api'
import { Zap, DollarSign, TrendingDown } from 'lucide-react'

const formatRupiah = (val) => `Rp ${(val / 1_000_000).toFixed(0)}M`

export default function OptimizationPanel() {
  const [budget, setBudget] = useState(500)
  const [result, setResult] = useState(null)

  const optimizeMutation = useMutation({
    mutationFn: api.runOptimization,
    onSuccess: (data) => setResult(data),
  })

  const runOptimization = () => {
    optimizeMutation.mutate({
      budget_rupiah: budget * 1_000_000,
      max_extra_workers: 8,
      n_runs: 300,
    })
  }

  return (
    <div className="space-y-6">
      <Card>
        <SectionHeader
          title="Resource Optimization Engine"
          subtitle="Find the optimal worker allocation to minimize delay within budget"
        />
        <div className="flex items-end gap-6">
          <div className="flex-1">
            <label className="text-xs font-semibold text-surface-700 mb-2 block">Budget (Million Rupiah)</label>
            <div className="flex items-center gap-3">
              <input
                type="range"
                min={100}
                max={2000}
                step={50}
                value={budget}
                onChange={(e) => setBudget(parseInt(e.target.value))}
                className="flex-1 h-2 bg-surface-200 rounded-full appearance-none cursor-pointer accent-brand-600"
              />
              <div className="bg-surface-50 border border-surface-200 rounded-lg px-3 py-2 text-sm font-bold min-w-[120px] text-center">
                Rp {budget}M
              </div>
            </div>
          </div>
          <Button onClick={runOptimization} loading={optimizeMutation.isPending}>
            <Zap size={16} /> Find Optimal Strategy
          </Button>
        </div>
      </Card>

      <AnimatePresence>
        {result && (
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0 }}
            className="space-y-6"
          >
            <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
              <Card className="border-emerald-200 bg-emerald-50/30">
                <p className="text-xs text-surface-700/60 font-medium">Total Delay Reduction</p>
                <p className="text-3xl font-bold text-emerald-700 mt-1">{result.total_delay_reduction_days}d</p>
                <p className="text-xs text-emerald-600 font-semibold">{result.total_delay_reduction_pct}% improvement</p>
              </Card>
              <Card>
                <p className="text-xs text-surface-700/60 font-medium">Optimized Completion</p>
                <p className="text-3xl font-bold mt-1">{result.optimized_mean_completion}d</p>
                <p className="text-xs text-surface-700/50">Was: {result.baseline_mean_completion}d</p>
              </Card>
              <Card>
                <p className="text-xs text-surface-700/60 font-medium">Investment</p>
                <p className="text-3xl font-bold mt-1">{result.total_cost_formatted}</p>
                <p className="text-xs text-surface-700/50">of {result.budget_formatted} budget</p>
              </Card>
              <Card>
                <p className="text-xs text-surface-700/60 font-medium">Optimized P90</p>
                <p className="text-3xl font-bold mt-1">{result.optimized_p90}d</p>
                <p className="text-xs text-surface-700/50">Was: {result.baseline_p90}d</p>
              </Card>
            </div>

            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
              <Card>
                <SectionHeader title="Recommended Actions" subtitle="Ranked by cost-efficiency" />
                <div className="space-y-2">
                  {result.recommendations.map((rec, i) => (
                    <div key={rec.task_id} className="p-3 rounded-xl bg-surface-50 hover:bg-surface-100 transition-colors">
                      <div className="flex items-start justify-between">
                        <div className="flex-1">
                          <p className="text-sm font-semibold text-surface-900">{rec.action}</p>
                          <p className="text-xs text-surface-700/50 mt-0.5">
                            Reduces delay by {rec.delay_reduction_days}d ({rec.delay_reduction_pct}%)
                          </p>
                        </div>
                        <div className="text-right ml-3">
                          <p className="text-sm font-bold text-surface-900">{rec.cost_formatted}</p>
                          <Badge label={`+${rec.extra_workers} workers`} variant="default" />
                        </div>
                      </div>
                    </div>
                  ))}
                </div>
              </Card>

              <Card>
                <SectionHeader title="Cost vs Delay Tradeoff" subtitle="Incremental benefit of each investment" />
                {result.cost_delay_tradeoff && result.cost_delay_tradeoff.length > 0 ? (
                  <ResponsiveContainer width="100%" height={280}>
                    <LineChart data={result.cost_delay_tradeoff}>
                      <CartesianGrid strokeDasharray="3 3" stroke="#f1f5f9" />
                      <XAxis
                        dataKey="cumulative_cost"
                        tickFormatter={(v) => formatRupiah(v)}
                        tick={{ fontSize: 10, fill: '#94a3b8' }}
                        tickLine={false}
                        axisLine={false}
                      />
                      <YAxis
                        dataKey="mean_completion"
                        tick={{ fontSize: 10, fill: '#94a3b8' }}
                        tickLine={false}
                        axisLine={false}
                        label={{ value: 'Days', angle: -90, position: 'insideLeft', fontSize: 11, fill: '#94a3b8' }}
                      />
                      <RTooltip
                        contentStyle={{ background: '#fff', border: '1px solid #e2e8f0', borderRadius: 12, fontSize: 12, boxShadow: '0 4px 12px rgba(0,0,0,0.08)' }}
                        formatter={(val, name) => {
                          if (name === 'mean_completion') return [`${val} days`, 'Mean Completion']
                          if (name === 'p90_completion') return [`${val} days`, 'P90 Completion']
                          return [val, name]
                        }}
                        labelFormatter={(val) => `Investment: ${formatRupiah(val)}`}
                      />
                      <Line type="monotone" dataKey="mean_completion" stroke="#3b82f6" strokeWidth={2.5} dot={{ fill: '#3b82f6', r: 4 }} />
                      <Line type="monotone" dataKey="p90_completion" stroke="#f59e0b" strokeWidth={2} dot={{ fill: '#f59e0b', r: 3 }} strokeDasharray="5 3" />
                    </LineChart>
                  </ResponsiveContainer>
                ) : (
                  <p className="text-sm text-surface-700/50">No tradeoff data available.</p>
                )}
              </Card>
            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  )
}
