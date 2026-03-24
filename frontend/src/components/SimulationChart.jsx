import { BarChart, Bar, XAxis, YAxis, CartesianGrid, ResponsiveContainer, ReferenceLine, Tooltip as RTooltip, Cell } from 'recharts'
import { Card, SectionHeader } from './ui'

export default function SimulationChart({ data, baseline }) {
  if (!data || !data.histogram) return null

  const chartData = data.histogram.map(b => ({
    name: `${Math.round(b.bin_start)}`,
    count: b.count,
    isP90: b.bin_start <= data.p90 && b.bin_end >= data.p90,
    isP50: b.bin_start <= data.p50 && b.bin_end >= data.p50,
  }))

  return (
    <Card>
      <SectionHeader
        title="Completion Time Distribution"
        subtitle={`${data.n_runs} Monte Carlo simulations`}
      />
      <div className="flex gap-6 mb-4 text-xs">
        <div className="flex items-center gap-2">
          <div className="w-2.5 h-2.5 rounded-full bg-brand-500" />
          <span className="text-surface-700/60">Mean: <strong className="text-surface-900">{data.mean_completion}d</strong></span>
        </div>
        <div className="flex items-center gap-2">
          <div className="w-2.5 h-2.5 rounded-full bg-amber-500" />
          <span className="text-surface-700/60">P90: <strong className="text-surface-900">{data.p90}d</strong></span>
        </div>
        <div className="flex items-center gap-2">
          <div className="w-2.5 h-2.5 rounded-full bg-red-500" />
          <span className="text-surface-700/60">P95: <strong className="text-surface-900">{data.p95}d</strong></span>
        </div>
        {baseline && (
          <div className="flex items-center gap-2">
            <div className="w-2.5 h-2.5 rounded-full bg-surface-400" />
            <span className="text-surface-700/60">Baseline: <strong className="text-surface-900">{baseline.mean_completion}d</strong></span>
          </div>
        )}
      </div>
      <ResponsiveContainer width="100%" height={260}>
        <BarChart data={chartData} barCategoryGap={1}>
          <CartesianGrid strokeDasharray="3 3" stroke="#f1f5f9" vertical={false} />
          <XAxis dataKey="name" tick={{ fontSize: 10, fill: '#94a3b8' }} tickLine={false} axisLine={false} label={{ value: 'Days', position: 'insideBottom', offset: -2, fontSize: 11, fill: '#94a3b8' }} />
          <YAxis tick={{ fontSize: 10, fill: '#94a3b8' }} tickLine={false} axisLine={false} label={{ value: 'Frequency', angle: -90, position: 'insideLeft', offset: 10, fontSize: 11, fill: '#94a3b8' }} />
          <RTooltip
            contentStyle={{ background: '#fff', border: '1px solid #e2e8f0', borderRadius: 12, fontSize: 12, boxShadow: '0 4px 12px rgba(0,0,0,0.08)' }}
            formatter={(val) => [`${val} runs`, 'Count']}
          />
          <ReferenceLine x={`${Math.round(data.p50)}`} stroke="#3b82f6" strokeDasharray="4 4" strokeWidth={2} />
          <ReferenceLine x={`${Math.round(data.p90)}`} stroke="#f59e0b" strokeDasharray="4 4" strokeWidth={2} />
          <ReferenceLine x={`${Math.round(data.p95)}`} stroke="#ef4444" strokeDasharray="4 4" strokeWidth={2} />
          <Bar dataKey="count" radius={[3, 3, 0, 0]}>
            {chartData.map((entry, i) => (
              <Cell key={i} fill={entry.isP90 ? '#f59e0b' : '#3b82f6'} fillOpacity={0.75} />
            ))}
          </Bar>
        </BarChart>
      </ResponsiveContainer>
    </Card>
  )
}
