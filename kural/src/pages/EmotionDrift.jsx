import DashboardLayout from '../components/DashboardLayout'
import { LineChart, Line, XAxis, YAxis, Tooltip, CartesianGrid, ResponsiveContainer, Legend } from 'recharts'
import { TrendingUp, TrendingDown, Minus } from 'lucide-react'
import { useDashboard, formatEmotion } from '../hooks/useDashboard'

const DIMS = [
  { key: 'Stress',               color: '#f97316', label: 'Stress' },
  { key: 'Anxiety',              color: '#eab308', label: 'Anxiety' },
  { key: 'Depressive Affect',    color: '#3b82f6', label: 'Depressive' },
  { key: 'Positive Affect',      color: '#22c55e', label: 'Positive' },
  { key: 'Cognitive Clarity',    color: '#06b6d4', label: 'Clarity' },
  { key: 'Social Connectedness', color: '#8b5cf6', label: 'Social' },
  { key: 'Motivation',           color: '#6366f1', label: 'Motivation' },
]

const emotionColors = {
  stress:    'bg-orange-500/20 text-orange-400',
  anxiety:   'bg-yellow-500/20 text-yellow-400',
  sadness:   'bg-blue-500/20 text-blue-400',
  joy:       'bg-green-500/20 text-green-400',
  anger:     'bg-red-500/20 text-red-400',
  optimism:  'bg-indigo-500/20 text-indigo-400',
  loneliness:'bg-purple-500/20 text-purple-400',
  neutral:   'bg-gray-500/20 text-gray-400',
  confusion: 'bg-cyan-500/20 text-cyan-400',
}

function pct(v) { return Math.round((v ?? 0) * 100) }

function TrendIcon({ slope }) {
  if (slope > 0.02) return <TrendingUp size={13} className="text-red-400" />
  if (slope < -0.02) return <TrendingDown size={13} className="text-green-400" />
  return <Minus size={13} className="text-gray-400" />
}

function burnoutColor(score) {
  if (score >= 0.7) return 'text-red-400'
  if (score >= 0.5) return 'text-orange-400'
  if (score >= 0.3) return 'text-yellow-400'
  return 'text-green-400'
}

export default function EmotionDrift() {
  const { data, loading } = useDashboard()

  if (loading || !data) {
    return <DashboardLayout><div className="p-6 text-gray-400">Loading...</div></DashboardLayout>
  }

  const timeline = data.drift_timeline || []

  const chartData = timeline.map(p => ({
    label: p.day || p.date,
    'Stress':    pct(p.Stress),
    'Anxiety':   pct(p.Anxiety),
    'Burnout':   p.burnout_score != null ? Math.round(p.burnout_score * 100) : null,
    'Motivation':pct(p.Motivation),
  }))

  const fullChartData = timeline.map(p => ({
    label: p.day || p.date,
    'Stress':               pct(p.Stress),
    'Anxiety':              pct(p.Anxiety),
    'Depressive Affect':    pct(p['Depressive Affect'] ?? p.Depressive_Affect),
    'Positive Affect':      pct(p['Positive Affect']   ?? p.Positive_Affect),
    'Cognitive Clarity':    pct(p['Cognitive Clarity'] ?? p.Cognitive_Clarity),
    'Social Connectedness': pct(p['Social Connectedness'] ?? p.Social_Connectedness),
    'Motivation':           pct(p.Motivation),
  }))

  const latest = timeline[timeline.length - 1]
  const first  = timeline[0]
  const driftScore = latest ? ((pct(latest.Stress) + pct(latest.Anxiety)) / 200).toFixed(2) : '0.00'

  // Drift summary: compare first vs last interaction
  const driftSummary = latest && first && timeline.length > 1
    ? DIMS.map(d => {
        const startVal = pct(first[d.key] ?? first[d.key.replace(/ /g, '_')])
        const endVal   = pct(latest[d.key] ?? latest[d.key.replace(/ /g, '_')])
        return { ...d, start: startVal, end: endVal, delta: endVal - startVal }
      })
    : []

  const emotionSequence = timeline.filter(p => p.emotion).map(p => p.emotion)
  const uniqueEmotions = [...new Set(emotionSequence)]

  return (
    <DashboardLayout>
      <div className="p-6 space-y-6">
        <div className="flex items-start justify-between">
          <div>
            <h1 className="text-2xl font-bold text-gray-900 dark:text-white">Emotion Drift Analysis</h1>
            <p className="text-gray-500 dark:text-gray-400 text-sm mt-1">
              {timeline.length} interaction{timeline.length !== 1 ? 's' : ''} tracked · all 7 emotional dimensions
            </p>
          </div>
          <div className="glass-card px-4 py-3 flex items-center gap-2">
            <TrendingUp size={18} className="text-orange-400" />
            <div>
              <div className="text-xs text-gray-500">Current Drift Score</div>
              <div className="font-bold text-orange-400">{driftScore} <span className="text-xs font-normal text-gray-500">/ 1.0</span></div>
            </div>
          </div>
        </div>

        {/* Trend chart: Stress, Anxiety, Burnout, Motivation */}
        <div className="glass-card p-6">
          <h3 className="font-bold text-gray-900 dark:text-white mb-1">Stress · Anxiety · Burnout · Motivation</h3>
          <p className="text-xs text-gray-500 mb-4">Key indicators across every interaction</p>
          {chartData.length > 1 ? (
            <ResponsiveContainer width="100%" height={240}>
              <LineChart data={chartData}>
                <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.05)" />
                <XAxis dataKey="label" tick={{ fontSize: 11, fill: '#9ca3af' }} axisLine={false} tickLine={false} />
                <YAxis domain={[0, 100]} tick={{ fontSize: 11, fill: '#9ca3af' }} axisLine={false} tickLine={false} unit="%" />
                <Tooltip
                  contentStyle={{ background: 'rgba(17,24,39,0.95)', border: '1px solid rgba(255,255,255,0.1)', borderRadius: '12px', color: '#fff', fontSize: 12 }}
                  formatter={(v, name) => [v != null ? `${v}%` : '—', name]}
                />
                <Legend wrapperStyle={{ fontSize: 12, paddingTop: 12 }} />
                <Line type="monotone" dataKey="Stress"     stroke="#f97316" strokeWidth={2} dot={{ r: 3 }} name="Stress" />
                <Line type="monotone" dataKey="Anxiety"    stroke="#eab308" strokeWidth={2} dot={{ r: 3 }} name="Anxiety" />
                <Line type="monotone" dataKey="Burnout"    stroke="#ef4444" strokeWidth={2} dot={{ r: 3 }} name="Burnout" strokeDasharray="4 2" />
                <Line type="monotone" dataKey="Motivation" stroke="#6366f1" strokeWidth={2} dot={{ r: 3 }} name="Motivation" />
              </LineChart>
            </ResponsiveContainer>
          ) : (
            <p className="text-sm text-gray-500">Send at least 2 messages to see trends.</p>
          )}
        </div>

        {/* Full 7D chart */}
        <div className="glass-card p-6">
          <h3 className="font-bold text-gray-900 dark:text-white mb-4">7D Drift Over Time</h3>
          {fullChartData.length > 1 ? (
            <ResponsiveContainer width="100%" height={260}>
              <LineChart data={fullChartData}>
                <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.05)" />
                <XAxis dataKey="label" tick={{ fontSize: 11, fill: '#9ca3af' }} axisLine={false} tickLine={false} />
                <YAxis domain={[0, 100]} tick={{ fontSize: 11, fill: '#9ca3af' }} axisLine={false} tickLine={false} unit="%" />
                <Tooltip
                  contentStyle={{ background: 'rgba(17,24,39,0.95)', border: '1px solid rgba(255,255,255,0.1)', borderRadius: '12px', color: '#fff', fontSize: 12 }}
                  formatter={(v, name) => [`${v}%`, name]}
                />
                <Legend wrapperStyle={{ fontSize: 12, paddingTop: 12 }} />
                {DIMS.map(d => (
                  <Line key={d.key} type="monotone" dataKey={d.key} stroke={d.color} strokeWidth={2} dot={false} name={d.label} />
                ))}
              </LineChart>
            </ResponsiveContainer>
          ) : (
            <p className="text-sm text-gray-500">Chat with KURAL to build your drift timeline.</p>
          )}
        </div>

        {/* Drift Summary */}
        {driftSummary.length > 0 && (
          <div className="glass-card p-6">
            <h3 className="font-bold text-gray-900 dark:text-white mb-1">Drift Summary</h3>
            <p className="text-xs text-gray-500 mb-4">
              Change from interaction #1 to #{timeline.length} ·&nbsp;
              Emotions seen: {uniqueEmotions.map(e => formatEmotion(e)).join(', ')}
            </p>
            <div className="grid grid-cols-2 sm:grid-cols-4 lg:grid-cols-7 gap-3">
              {driftSummary.map(d => (
                <div key={d.key} className="rounded-xl border border-white/5 bg-white/2 p-3 space-y-2">
                  <div className="text-xs text-gray-400 font-medium">{d.label}</div>
                  <div className="flex items-center gap-1">
                    <TrendIcon slope={d.delta / 100} />
                    <span className={`text-sm font-bold ${d.delta > 5 ? 'text-red-400' : d.delta < -5 ? 'text-green-400' : 'text-gray-300'}`}>
                      {d.delta > 0 ? '+' : ''}{d.delta}%
                    </span>
                  </div>
                  <div className="text-[10px] text-gray-500">{d.start}% → {d.end}%</div>
                  <div className="w-full bg-gray-700 rounded-full h-1">
                    <div className="h-1 rounded-full" style={{ width: `${d.end}%`, background: d.color }} />
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* Emotion History — per interaction */}
        <div className="glass-card p-6">
          <h3 className="font-bold text-gray-900 dark:text-white mb-6">Emotion History</h3>
          {timeline.length ? (
            <div className="space-y-3">
              {[...timeline].reverse().map((item, i) => {
                const dims = DIMS.map(d => ({
                  ...d,
                  value: pct(item[d.key] ?? item[d.key.replace(/ /g, '_')]),
                }))
                const emotionKey = (item.emotion || 'neutral').toLowerCase()
                return (
                  <div key={i} className="rounded-xl border border-white/5 bg-white/2 p-4 space-y-3">
                    <div className="flex items-center justify-between flex-wrap gap-2">
                      <div className="flex items-center gap-3">
                        <div className="w-7 h-7 rounded-full gradient-bg flex items-center justify-center text-white text-xs font-bold flex-shrink-0">
                          {item.interaction_index ?? (timeline.length - i)}
                        </div>
                        <div>
                          <div className="text-sm font-semibold text-gray-900 dark:text-white">{item.date}</div>
                          <div className="text-xs text-indigo-400 font-medium">{item.dominant}</div>
                        </div>
                      </div>
                      <div className="flex items-center gap-2">
                        {item.emotion && (
                          <span className={`text-xs px-2 py-0.5 rounded-full font-medium ${emotionColors[emotionKey] || emotionColors.neutral}`}>
                            {formatEmotion(item.emotion)}
                          </span>
                        )}
                        {item.burnout_score != null && (
                          <span className={`text-xs font-semibold ${burnoutColor(item.burnout_score)}`}>
                            Burnout {Math.round(item.burnout_score * 100)}%
                          </span>
                        )}
                      </div>
                    </div>
                    <div className="grid grid-cols-2 sm:grid-cols-4 lg:grid-cols-7 gap-2">
                      {dims.map(d => (
                        <div key={d.key}>
                          <div className="flex justify-between text-xs mb-1">
                            <span className="text-gray-400">{d.label}</span>
                            <span className="font-semibold" style={{ color: d.color }}>{d.value}%</span>
                          </div>
                          <div className="w-full bg-gray-700 rounded-full h-1.5">
                            <div className="h-1.5 rounded-full transition-all" style={{ width: `${d.value}%`, background: d.color }} />
                          </div>
                        </div>
                      ))}
                    </div>
                  </div>
                )
              })}
            </div>
          ) : (
            <p className="text-sm text-gray-500">No drift data yet. Start chatting with KURAL.</p>
          )}
        </div>
      </div>
    </DashboardLayout>
  )
}
