const BASE_URL = '/api'

async function fetchJSON(url, options = {}) {
  const res = await fetch(`${BASE_URL}${url}`, {
    headers: { 'Content-Type': 'application/json' },
    ...options,
  })
  if (!res.ok) throw new Error(`API error: ${res.status}`)
  return res.json()
}

export const api = {
  getOverview: () => fetchJSON('/project/overview'),
  getTasks: () => fetchJSON('/project/tasks'),
  getGraph: () => fetchJSON('/graph'),
  getBottlenecks: () => fetchJSON('/graph/bottlenecks'),
  getPredictions: () => fetchJSON('/predictions'),
  getSimulation: () => fetchJSON('/simulation'),
  runScenario: (params) =>
    fetchJSON('/simulation/scenario', { method: 'POST', body: JSON.stringify(params) }),
  getWorkerImpact: (params) =>
    fetchJSON('/causal/worker-impact', { method: 'POST', body: JSON.stringify(params) }),
  runOptimization: (params) =>
    fetchJSON('/optimize', { method: 'POST', body: JSON.stringify(params) }),
}
