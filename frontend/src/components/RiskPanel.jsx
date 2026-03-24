import { BarChart, Bar, XAxis, YAxis, CartesianGrid, ResponsiveContainer, Tooltip as RTooltip } from 'recharts'
import { Card, SectionHeader, Badge } from './ui'

export default function RiskPanel({ predictions, featureImportance }) {
  if (!predictions) return null

  const topRisky = [...predictions]
    .sort((a, b) => b.delay_probability - a.delay_probability)
    .slice(0, 5)

  const importanceData = (featureImportance || []).slice(0, 8).map(f => ({
    name: f.feature.replace(/_/g, ' '),
    value: Math.round(f.importance * 100),
  }))

  return (
    <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
      <Card>
        <SectionHeader title="Top 5 Risky Tasks" subtitle="Highest delay probability" />
        <div className="space-y-3">
          {topRisky.map((t, i) => (
            <div key={t.task_id} className="flex items-center gap-3 p-3 rounded-xl bg-surface-50 hover:bg-surface-100 transition-colors">
              <div className="w-8 h-8 rounded-lg bg-red-50 text-red-600 flex items-center justify-center text-sm font-bold">
                {i + 1}
              </div>
              <div className="flex-1 min-w-0">
                <p className="text-sm font-semibold text-surface-900 truncate">{t.task_name}</p>
                <p className="text-xs text-surface-700/50">{t.task_id} | +{t.expected_delay_days}d expected delay</p>
              </div>
              <div className="text-right">
                <p className="text-lg font-bold text-surface-900">{Math.round(t.delay_probability * 100)}%</p>
                <Badge label={t.risk_level} variant={t.risk_level} />
              </div>
            </div>
          ))}
        </div>
      </Card>
      <Card>
        <SectionHeader title="Feature Importance" subtitle="What drives delay predictions" />
        <ResponsiveContainer width="100%" height={280}>
          <BarChart data={importanceData} layout="vertical" barCategoryGap={6}>
            <CartesianGrid strokeDasharray="3 3" stroke="#f1f5f9" horizontal={false} />
            <XAxis type="number" tick={{ fontSize: 10, fill: '#94a3b8' }} tickLine={false} axisLine={false} />
            <YAxis type="category" dataKey="name" tick={{ fontSize: 11, fill: '#64748b' }} tickLine={false} axisLine={false} width={120} />
            <RTooltip
              contentStyle={{ background: '#fff', border: '1px solid #e2e8f0', borderRadius: 12, fontSize: 12, boxShadow: '0 4px 12px rgba(0,0,0,0.08)' }}
              formatter={(val) => [`${val}%`, 'Importance']}
            />
            <Bar dataKey="value" fill="#3b82f6" radius={[0, 6, 6, 0]} fillOpacity={0.8} />
          </BarChart>
        </ResponsiveContainer>
      </Card>
    </div>
  )
}
