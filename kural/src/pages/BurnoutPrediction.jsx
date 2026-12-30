import DashboardLayout from '../components/DashboardLayout'
import { LineChart, Line, XAxis, YAxis, Tooltip, CartesianGrid, ResponsiveContainer } from 'recharts'
import { AlertTriangle, Brain } from 'lucide-react'
import { useDashboard } from '../hooks/useDashboard'

const riskLevels = [
  { label: 'Low', range: '0–25', color: '#22c55e', bg: 'bg-green-500/10' },
  { label: 'Mild', range: '26–50', color: '#eab308', bg: 'bg-yellow-500/10' },
  { label: 'Moderate', range: '51–75', color: '#f97316', bg: 'bg-orange-500/10' },
  { label: 'High', range: '76–100', color: '#ef4444', bg: 'bg-red-500/10' },
]

export default function BurnoutPrediction() {
  const { data, loading } = useDashboard()

  if (loading || !data) {
    return <DashboardLayout><div className="p-6 text-gray-400">Loading...</div></DashboardLayout>
  }

  const score = Math.round(data.current_burnout_score * 100)
  const risk = data.burnout_level
  const riskColor = risk === 'High' ? '#ef4444' : risk === 'Moderate' ? '#f97316' : risk === 'Mild' ? '#eab308' : '#22c55e'
  const state = data.emotional_state || {}

  const reasons = [
    { text: `Stress level at ${Math.round((state.Stress ?? 0) * 100)}%`, weight: Math.round((state.Stress ?? 0) * 100) },
    { text: `Anxiety level at ${Math.round((state.Anxiety ?? 0) * 100)}%`, weight: Math.round((state.Anxiety ?? 0) * 100) },
    { text: `Motivation at ${Math.round((state.Motivation ?? 0) * 100)}%`, weight: 100 - Math.round((state.Motivation ?? 0) * 100) },
    { text: `Positive affect at ${Math.round(((state['Positive Affect'] ?? state.Positive_Affect ?? 0)) * 100)}%`, weight: 100 - Math.round(((state['Positive Affect'] ?? state.Positive_Affect ?? 0)) * 100) },
    { text: `Social connectedness at ${Math.round(((state['Social Connectedness'] ?? state.Social_Connectedness ?? 0)) * 100)}%`, weight: 100 - Math.round(((state['Social Connectedness'] ?? state.Social_Connectedness ?? 0)) * 100) },
  ].sort((a, b) => b.weight - a.weight)

  const burnoutTrend = (data.drift_timeline || []).map((d, i) => ({
    week: d.day || `W${i + 1}`,
    risk: Math.round(((d.Stress ?? 0) + (d.Anxiety ?? 0)) / 2 * 100),
  }))

  return (
    <DashboardLayout>
      <div className="p-6 space-y-6">
        <div>
          <h1 className="text-2xl font-bold text-gray-900 dark:text-white">Burnout Prediction</h1>
          <p className="text-gray-500 dark:text-gray-400 text-sm mt-1">AI-powered academic burnout risk assessment from your RoBERTa model.</p>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          <div className="glass-card p-8 flex flex-col items-center">
            <h3 className="font-bold text-gray-900 dark:text-white mb-6">Risk Score</h3>
            <div className="relative w-56 h-56">
              <svg viewBox="0 0 200 200" className="w-full h-full -rotate-90">
                <circle cx="100" cy="100" r="80" fill="none" stroke="rgba(255,255,255,0.05)" strokeWidth="20" />
                <circle cx="100" cy="100" r="80" fill="none"
                  stroke="url(#burnoutGauge)" strokeWidth="20"
                  strokeDasharray={`${(score / 100) * 502} 502`}
                  strokeLinecap="round" className="transition-all duration-1000" />
                <defs>
                  <linearGradient id="burnoutGauge" x1="0%" y1="0%" x2="100%" y2="0%">
                    <stop offset="0%" stopColor="#22c55e" />
                    <stop offset="33%" stopColor="#eab308" />
                    <stop offset="66%" stopColor="#f97316" />
                    <stop offset="100%" stopColor="#ef4444" />
                  </linearGradient>
                </defs>
              </svg>
              <div className="absolute inset-0 flex flex-col items-center justify-center">
                <div className="text-5xl font-black text-gray-900 dark:text-white">{score}</div>
                <div className="text-sm font-semibold mt-1" style={{ color: riskColor }}>{risk} Risk</div>
                <div className="text-xs text-gray-500 mt-1">out of 100</div>
              </div>
            </div>

            <div className="grid grid-cols-2 gap-2 w-full mt-4">
              {riskLevels.map(r => (
                <div key={r.label} className={`${r.bg} rounded-xl p-3 text-center ${risk === r.label ? 'ring-2 ring-offset-2 ring-offset-gray-950' : ''}`}
                  style={risk === r.label ? { ringColor: r.color } : {}}>
                  <div className="text-xs font-bold" style={{ color: r.color }}>{r.label}</div>
                  <div className="text-xs text-gray-500">{r.range}</div>
                </div>
              ))}
            </div>
          </div>

          <div className="lg:col-span-2 glass-card p-6">
            <h3 className="font-bold text-gray-900 dark:text-white mb-4 flex items-center gap-2">
              <AlertTriangle size={18} className="text-orange-400" /> Contributing Factors
            </h3>
            <div className="space-y-4">
              {reasons.map((r, i) => (
                <div key={i}>
                  <div className="flex justify-between text-sm mb-1">
                    <span className="text-gray-400">{r.text}</span>
                    <span className="text-gray-300 font-medium">{r.weight}%</span>
                  </div>
                  <div className="w-full bg-gray-700 rounded-full h-2">
                    <div className="h-2 rounded-full bg-gradient-to-r from-indigo-500 to-orange-500" style={{ width: `${r.weight}%` }} />
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>

        {burnoutTrend.length > 0 && (
          <div className="glass-card p-6">
            <h3 className="font-bold text-gray-900 dark:text-white mb-4 flex items-center gap-2">
              <Brain size={18} /> Burnout Trend
            </h3>
            <ResponsiveContainer width="100%" height={200}>
              <LineChart data={burnoutTrend}>
                <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.05)" />
                <XAxis dataKey="week" tick={{ fontSize: 12, fill: '#9ca3af' }} axisLine={false} tickLine={false} />
                <YAxis tick={{ fontSize: 12, fill: '#9ca3af' }} axisLine={false} tickLine={false} />
                <Tooltip contentStyle={{ background: 'rgba(17,24,39,0.9)', border: '1px solid rgba(255,255,255,0.1)', borderRadius: '12px', color: '#fff' }} />
                <Line type="monotone" dataKey="risk" stroke="#f97316" strokeWidth={2} dot={{ fill: '#f97316', r: 4 }} name="Risk Score" />
              </LineChart>
            </ResponsiveContainer>
          </div>
        )}
      </div>
    </DashboardLayout>
  )
}
