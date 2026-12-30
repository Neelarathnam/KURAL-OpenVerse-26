import DashboardLayout from '../components/DashboardLayout'
import { RadarChart, Radar, PolarGrid, PolarAngleAxis, ResponsiveContainer, LineChart, Line, XAxis, YAxis, Tooltip, CartesianGrid } from 'recharts'
import { useDashboard, emotionalStateToRadar, weeklyTrendToChart, formatEmotion } from '../hooks/useDashboard'

const dimColors = ['#f97316', '#eab308', '#3b82f6', '#22c55e', '#8b5cf6', '#06b6d4', '#6366f1']
const dimEmojis = ['😰', '😟', '😢', '😊', '🧠', '🤝', '⚡']

export default function EmotionAnalysis() {
  const { data, loading } = useDashboard()

  if (loading || !data) {
    return <DashboardLayout><div className="p-6 text-gray-400">Loading...</div></DashboardLayout>
  }

  const state = data.emotional_state || {}
  const dims = [
    { name: 'Stress', key: 'Stress', alt: 'Stress' },
    { name: 'Anxiety', key: 'Anxiety', alt: 'Anxiety' },
    { name: 'Depressive', key: 'Depressive Affect', alt: 'Depressive_Affect' },
    { name: 'Positive', key: 'Positive Affect', alt: 'Positive_Affect' },
    { name: 'Clarity', key: 'Cognitive Clarity', alt: 'Cognitive_Clarity' },
    { name: 'Social', key: 'Social Connectedness', alt: 'Social_Connectedness' },
    { name: 'Motivation', key: 'Motivation', alt: 'Motivation' },
  ]
  const emotions = dims.map((d, i) => ({
    name: d.name,
    value: Math.round(((state[d.key] ?? state[d.alt] ?? 0)) * 100),
    color: dimColors[i],
    emoji: dimEmojis[i],
  })).sort((a, b) => b.value - a.value)

  const radarData = emotionalStateToRadar(state)
  const emotionTrendData = weeklyTrendToChart(data.weekly_trend)

  return (
    <DashboardLayout>
      <div className="p-6 space-y-6">
        <div>
          <h1 className="text-2xl font-bold text-gray-900 dark:text-white">Emotion Analysis</h1>
          <p className="text-gray-500 dark:text-gray-400 text-sm mt-1">
            Live analysis from your RoBERTa-powered pipeline · Last emotion: {formatEmotion(data.last_emotion)}
          </p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
          {emotions.slice(0, 7).map(e => (
            <div key={e.name} className="glass-card p-4 flex flex-col items-center gap-2">
              <span className="text-3xl">{e.emoji}</span>
              <div className="font-semibold text-gray-900 dark:text-white text-sm">{e.name}</div>
              <div className="w-full bg-gray-200 dark:bg-gray-700 rounded-full h-1.5">
                <div className="h-1.5 rounded-full" style={{ width: `${e.value}%`, background: e.color }} />
              </div>
              <div className="text-xs font-bold" style={{ color: e.color }}>{e.value}%</div>
            </div>
          ))}
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          <div className="glass-card p-6">
            <h3 className="font-bold text-gray-900 dark:text-white mb-4">7D Radar Analysis</h3>
            <ResponsiveContainer width="100%" height={280}>
              <RadarChart data={radarData}>
                <PolarGrid stroke="rgba(255,255,255,0.1)" />
                <PolarAngleAxis dataKey="dimension" tick={{ fontSize: 11, fill: '#9ca3af' }} />
                <Radar dataKey="value" stroke="#6366f1" fill="#6366f1" fillOpacity={0.25} strokeWidth={2} />
              </RadarChart>
            </ResponsiveContainer>
          </div>

          <div className="glass-card p-6">
            <h3 className="font-bold text-gray-900 dark:text-white mb-4">Weekly Emotion Trend</h3>
            <ResponsiveContainer width="100%" height={280}>
              <LineChart data={emotionTrendData}>
                <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.05)" />
                <XAxis dataKey="day" tick={{ fontSize: 12, fill: '#9ca3af' }} axisLine={false} tickLine={false} />
                <YAxis tick={{ fontSize: 12, fill: '#9ca3af' }} axisLine={false} tickLine={false} />
                <Tooltip contentStyle={{ background: 'rgba(17,24,39,0.9)', border: '1px solid rgba(255,255,255,0.1)', borderRadius: '12px', color: '#fff' }} />
                <Line type="monotone" dataKey="stress" stroke="#f97316" strokeWidth={2} dot={false} name="Stress" />
                <Line type="monotone" dataKey="anxiety" stroke="#eab308" strokeWidth={2} dot={false} name="Anxiety" />
                <Line type="monotone" dataKey="positive" stroke="#22c55e" strokeWidth={2} dot={false} name="Positive" />
                <Line type="monotone" dataKey="motivation" stroke="#6366f1" strokeWidth={2} dot={false} name="Motivation" />
              </LineChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>
    </DashboardLayout>
  )
}
