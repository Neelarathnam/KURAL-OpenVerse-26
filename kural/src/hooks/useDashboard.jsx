import { useEffect, useState, useContext, createContext, useCallback } from 'react'
import { api } from '../api/client'

const DashboardContext = createContext(null)

export function DashboardProvider({ children }) {
  const [data, setData] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)

  const refresh = useCallback(() => {
    setLoading(true)
    return api.getDashboard()
      .then(setData)
      .catch(err => setError(err.message))
      .finally(() => setLoading(false))
  }, [])

  useEffect(() => { refresh() }, [refresh])

  return (
    <DashboardContext.Provider value={{ data, loading, error, refresh }}>
      {children}
    </DashboardContext.Provider>
  )
}

export function useDashboard() {
  const ctx = useContext(DashboardContext)
  if (!ctx) throw new Error('useDashboard must be used within DashboardProvider')
  return ctx
}

export function emotionalStateToRadar(state) {
  if (!state) return []
  const g = (a, b) => state[a] ?? state[b] ?? 0
  return [
    { dimension: 'Stress', value: Math.round((state.Stress ?? 0) * 100) },
    { dimension: 'Anxiety', value: Math.round((state.Anxiety ?? 0) * 100) },
    { dimension: 'Depressive', value: Math.round(g('Depressive Affect', 'Depressive_Affect') * 100) },
    { dimension: 'Positive', value: Math.round(g('Positive Affect', 'Positive_Affect') * 100) },
    { dimension: 'Clarity', value: Math.round(g('Cognitive Clarity', 'Cognitive_Clarity') * 100) },
    { dimension: 'Social', value: Math.round(g('Social Connectedness', 'Social_Connectedness') * 100) },
    { dimension: 'Motivation', value: Math.round((state.Motivation ?? 0) * 100) },
  ]
}

export function weeklyTrendToChart(trend) {
  return (trend || []).map(d => ({
    day: d.day,
    stress: Math.round((d.stress ?? 0) * 100),
    anxiety: Math.round((d.anxiety ?? 0) * 100),
    positive: Math.round((d.positive ?? 0) * 100),
    motivation: Math.round((d.motivation ?? 0) * 100),
  }))
}

export function driftToChart(timeline) {
  return (timeline || []).map((d, i) => ({
    date: d.date || d.day || `D${i + 1}`,
    score: Math.round(((d.Stress ?? 0) + (d.Anxiety ?? 0)) / 2 * 100) / 100,
    dominant: d.dominant,
  }))
}

export function formatEmotion(emotion) {
  if (!emotion) return 'Neutral'
  return emotion.charAt(0).toUpperCase() + emotion.slice(1)
}
