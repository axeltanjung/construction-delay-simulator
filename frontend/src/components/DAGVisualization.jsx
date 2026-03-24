import { motion } from 'framer-motion'
import { Card, SectionHeader, Badge, Tooltip } from './ui'

const LAYER_SPACING_X = 200
const NODE_SPACING_Y = 100
const NODE_W = 170
const NODE_H = 72

function layoutNodes(nodes, edges) {
  const adj = {}
  const indeg = {}
  nodes.forEach(n => { adj[n.id] = []; indeg[n.id] = 0 })
  edges.forEach(e => { adj[e.source].push(e.target); indeg[e.target] = (indeg[e.target] || 0) + 1 })

  const layers = []
  const assigned = new Set()
  let remaining = new Set(nodes.map(n => n.id))

  while (remaining.size > 0) {
    const layer = []
    remaining.forEach(id => {
      const deps = edges.filter(e => e.target === id).map(e => e.source)
      if (deps.every(d => assigned.has(d))) layer.push(id)
    })
    if (layer.length === 0) break
    layers.push(layer)
    layer.forEach(id => { assigned.add(id); remaining.delete(id) })
  }

  const positions = {}
  layers.forEach((layer, li) => {
    const totalH = layer.length * NODE_H + (layer.length - 1) * (NODE_SPACING_Y - NODE_H)
    const startY = -totalH / 2
    layer.forEach((id, ni) => {
      positions[id] = {
        x: li * LAYER_SPACING_X + 40,
        y: startY + ni * NODE_SPACING_Y + 300,
      }
    })
  })
  return { positions, layers }
}

export default function DAGVisualization({ data }) {
  if (!data || !data.nodes) return null
  const { nodes, edges } = data
  const { positions } = layoutNodes(nodes, edges)

  const maxX = Math.max(...Object.values(positions).map(p => p.x)) + NODE_W + 80
  const maxY = Math.max(...Object.values(positions).map(p => p.y)) + NODE_H + 80
  const minY = Math.min(...Object.values(positions).map(p => p.y)) - 40

  return (
    <Card className="overflow-hidden p-0">
      <div className="p-5 border-b border-surface-100">
        <SectionHeader
          title="Task Dependency Graph"
          subtitle="Critical path highlighted in blue. Hover nodes for details."
        />
        <div className="flex gap-4 text-xs">
          <span className="flex items-center gap-1.5"><span className="w-3 h-3 rounded bg-brand-500 inline-block" /> Critical Path</span>
          <span className="flex items-center gap-1.5"><span className="w-3 h-3 rounded bg-surface-200 inline-block" /> Normal Task</span>
          <span className="flex items-center gap-1.5"><span className="w-3 h-3 rounded bg-red-100 inline-block border border-red-300" /> High Risk</span>
        </div>
      </div>
      <div className="overflow-x-auto overflow-y-auto" style={{ maxHeight: 520 }}>
        <svg width={maxX} height={maxY - minY + 40} viewBox={`0 ${minY - 20} ${maxX} ${maxY - minY + 40}`}>
          <defs>
            <marker id="arrow" viewBox="0 0 10 6" refX="10" refY="3" markerWidth="8" markerHeight="6" orient="auto">
              <path d="M0,0 L10,3 L0,6 Z" fill="#94a3b8" />
            </marker>
            <marker id="arrow-crit" viewBox="0 0 10 6" refX="10" refY="3" markerWidth="8" markerHeight="6" orient="auto">
              <path d="M0,0 L10,3 L0,6 Z" fill="#3b82f6" />
            </marker>
          </defs>
          {edges.map((e, i) => {
            const s = positions[e.source]
            const t = positions[e.target]
            if (!s || !t) return null
            return (
              <line key={i}
                x1={s.x + NODE_W} y1={s.y + NODE_H / 2}
                x2={t.x} y2={t.y + NODE_H / 2}
                stroke={e.is_critical ? '#3b82f6' : '#cbd5e1'}
                strokeWidth={e.is_critical ? 2.5 : 1.5}
                markerEnd={e.is_critical ? 'url(#arrow-crit)' : 'url(#arrow)'}
                strokeDasharray={e.is_critical ? '' : '6 3'}
              />
            )
          })}
          {nodes.map(node => {
            const pos = positions[node.id]
            if (!pos) return null
            const isCrit = node.on_critical_path
            return (
              <g key={node.id}>
                <rect
                  x={pos.x} y={pos.y} width={NODE_W} height={NODE_H} rx={12}
                  fill={isCrit ? '#eff6ff' : '#fff'}
                  stroke={isCrit ? '#3b82f6' : '#e2e8f0'}
                  strokeWidth={isCrit ? 2 : 1}
                />
                <text x={pos.x + 12} y={pos.y + 20} fontSize="10" fontWeight="600" fill="#1e293b">
                  {node.id}
                </text>
                <text x={pos.x + 12} y={pos.y + 35} fontSize="9" fill="#64748b">
                  {node.label.length > 20 ? node.label.slice(0, 18) + '...' : node.label}
                </text>
                <text x={pos.x + 12} y={pos.y + 52} fontSize="9" fill={isCrit ? '#2563eb' : '#94a3b8'}>
                  {node.duration}d planned | Slack: {node.slack}d
                </text>
                {node.complexity === 'high' && (
                  <circle cx={pos.x + NODE_W - 14} cy={pos.y + 14} r={5} fill="#ef4444" />
                )}
              </g>
            )
          })}
        </svg>
      </div>
    </Card>
  )
}
