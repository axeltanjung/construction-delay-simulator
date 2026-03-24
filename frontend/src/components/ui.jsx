import { motion } from 'framer-motion'

export function Card({ children, className = '', animate = true, ...props }) {
  const Wrapper = animate ? motion.div : 'div'
  const animProps = animate
    ? { initial: { opacity: 0, y: 12 }, animate: { opacity: 1, y: 0 }, transition: { duration: 0.35 } }
    : {}
  return (
    <Wrapper
      className={`bg-white rounded-2xl shadow-card border border-surface-100 p-6 ${className}`}
      {...animProps}
      {...props}
    >
      {children}
    </Wrapper>
  )
}

export function MetricCard({ label, value, sub, icon: Icon, color = 'brand', trend }) {
  const colorMap = {
    brand: 'bg-brand-50 text-brand-600',
    red: 'bg-red-50 text-red-600',
    amber: 'bg-amber-50 text-amber-600',
    green: 'bg-emerald-50 text-emerald-600',
  }
  return (
    <Card className="flex items-start gap-4">
      {Icon && (
        <div className={`p-3 rounded-xl ${colorMap[color]}`}>
          <Icon size={22} />
        </div>
      )}
      <div className="flex-1 min-w-0">
        <p className="text-sm text-surface-700/60 font-medium truncate">{label}</p>
        <p className="text-2xl font-bold text-surface-900 mt-0.5">{value}</p>
        {sub && <p className="text-xs text-surface-700/50 mt-1">{sub}</p>}
        {trend !== undefined && (
          <span className={`text-xs font-medium mt-1 inline-block ${trend < 0 ? 'text-emerald-600' : 'text-red-500'}`}>
            {trend < 0 ? '↓' : '↑'} {Math.abs(trend)} days
          </span>
        )}
      </div>
    </Card>
  )
}

export function Badge({ label, variant = 'default' }) {
  const variants = {
    default: 'bg-surface-100 text-surface-700',
    low: 'bg-emerald-50 text-emerald-700 border border-emerald-200',
    medium: 'bg-amber-50 text-amber-700 border border-amber-200',
    high: 'bg-red-50 text-red-700 border border-red-200',
  }
  return (
    <span className={`px-2.5 py-1 rounded-full text-xs font-semibold ${variants[variant]}`}>
      {label}
    </span>
  )
}

export function LoadingSkeleton({ rows = 3 }) {
  return (
    <div className="space-y-4 animate-pulse">
      {Array.from({ length: rows }).map((_, i) => (
        <div key={i} className="flex gap-4">
          <div className="h-10 w-10 rounded-xl bg-surface-200" />
          <div className="flex-1 space-y-2">
            <div className="h-4 bg-surface-200 rounded w-3/4" />
            <div className="h-3 bg-surface-100 rounded w-1/2" />
          </div>
        </div>
      ))}
    </div>
  )
}

export function SectionHeader({ title, subtitle, action }) {
  return (
    <div className="flex items-center justify-between mb-5">
      <div>
        <h2 className="text-lg font-bold text-surface-900">{title}</h2>
        {subtitle && <p className="text-sm text-surface-700/50 mt-0.5">{subtitle}</p>}
      </div>
      {action}
    </div>
  )
}

export function Button({ children, variant = 'primary', size = 'md', loading, className = '', ...props }) {
  const variants = {
    primary: 'bg-brand-600 hover:bg-brand-700 text-white shadow-sm',
    secondary: 'bg-white hover:bg-surface-50 text-surface-800 border border-surface-200 shadow-sm',
    ghost: 'hover:bg-surface-100 text-surface-700',
  }
  const sizes = {
    sm: 'px-3 py-1.5 text-xs',
    md: 'px-4 py-2.5 text-sm',
    lg: 'px-6 py-3 text-base',
  }
  return (
    <button
      className={`rounded-xl font-semibold transition-all duration-200 inline-flex items-center gap-2 disabled:opacity-50 ${variants[variant]} ${sizes[size]} ${className}`}
      disabled={loading}
      {...props}
    >
      {loading && (
        <svg className="animate-spin h-4 w-4" viewBox="0 0 24 24">
          <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" fill="none" />
          <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z" />
        </svg>
      )}
      {children}
    </button>
  )
}

export function Tooltip({ text, children }) {
  return (
    <div className="relative group inline-block">
      {children}
      <div className="absolute bottom-full left-1/2 -translate-x-1/2 mb-2 px-3 py-1.5 bg-surface-900 text-white text-xs rounded-lg opacity-0 group-hover:opacity-100 transition-opacity pointer-events-none whitespace-nowrap z-50">
        {text}
        <div className="absolute top-full left-1/2 -translate-x-1/2 border-4 border-transparent border-t-surface-900" />
      </div>
    </div>
  )
}
