import DashboardLayout from '../components/DashboardLayout'
import { PieChart, Pie, Cell, LineChart, Line, XAxis, YAxis, Tooltip, CartesianGrid, ResponsiveContainer, RadarChart, Radar, PolarGrid, PolarAngleAxis } from 'recharts'
import { useDashboard, emotionalStateToRadar, weeklyTrendToChart } from '../hooks/useDashboard'

const COLORS = ['#6366f1', '#f97316', '#22c55e', '#eab308']

function StatBox({ label, value, sub, color }) {
  return (
    <div className="glass-card p-5">
      <div className="text-3xl font-black mb-1" style={{ color }}>{value}</div>
      <div className="text-sm font-medium text-gray-900 dark:text-white">{label}</div>
      {sub && <div className="text-xs text-gray-500 mt-0.5">{sub}</div>}
    </div>
  )
}

export default function Analytics() {
  const { data, loading } = useDashboard()

  if (loading || !data) {
    return <DashboardLayout><div className="p-6 text-gray-400">Loading...</div></DashboardLayout>
  }

  const state = data.emotional_state || {}
  const radarData = emotionalStateToRadar(state)
  const emotionTrendData = weeklyTrendToChart(data.weekly_trend)
  const emotionDistribution = [
    { name: 'Stress', value: Math.round((state.Stress ?? 0) * 100), color: '#f97316' },
    { name: 'Anxiety', value: Math.round((state.Anxiety ?? 0) * 100), color: '#eab308' },
    { name: 'Positive', value: Math.round((state['Positive Affect'] ?? 0) * 100), color: '#22c55e' },
    { name: 'Motivation', value: Math.round((state.Motivation ?? 0) * 100), color: '#6366f1' },
  ]

  return (
    <DashboardLayout>
      <div className="p-6 space-y-6">
        <div>
          <h1 className="text-2xl font-bold text-gray-900 dark:text-white">Analytics</h1>
          <p className="text-gray-500 dark:text-gray-400 text-sm mt-1">Live insights from your KURAL sessions.</p>
        </div>

        <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
          <StatBox label="Conversations" value={data.conversation_count} sub="Total sessions" color="#6366f1" />
          <StatBox label="Burnout Score" value={`${Math.round(data.current_burnout_score * 100)}%`} sub={data.burnout_level} color="#f97316" />
          <StatBox label="Drift Points" value={data.drift_timeline?.length || 0} sub="Timeline entries" color="#22c55e" />
          <StatBox label="Recommendations" value={data.recommendations?.length || 0} sub="Active suggestions" color="#8b5cf6" />
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          <div className="glass-card p-6">
            <h3 className="font-bold text-gray-900 dark:text-white mb-4">Emotion Distribution</h3>
            <div className="flex items-center gap-6">
              <ResponsiveContainer width={180} height={180}>
                <PieChart>
                  <Pie data={emotionDistribution} cx="50%" cy="50%" innerRadius={50} outerRadius={80} paddingAngle={3} dataKey="value">
                    {emotionDistribution.map((e, i) => <Cell key={i} fill={e.color} />)}
                  </Pie>
                </PieChart>
              </ResponsiveContainer>
              <div className="space-y-2">
                {emotionDistribution.map(e => (
                  <div key={e.name} className="flex items-center gap-2 text-sm">
                    <div className="w-3 h-3 rounded-full" style={{ background: e.color }} />
                    <span className="text-gray-400">{e.name}</span>
                    <span className="text-gray-200 font-medium ml-auto">{e.value}%</span>
                  </div>
                ))}
              </div>
            </div>
          </div>

          <div className="glass-card p-6">
            <h3 className="font-bold text-gray-900 dark:text-white mb-4">7D Profile</h3>
            <ResponsiveContainer width="100%" height={220}>
              <RadarChart data={radarData}>
                <PolarGrid stroke="rgba(255,255,255,0.1)" />
                <PolarAngleAxis dataKey="dimension" tick={{ fontSize: 10, fill: '#9ca3af' }} />
                <Radar dataKey="value" stroke="#6366f1" fill="#6366f1" fillOpacity={0.2} strokeWidth={2} />
              </RadarChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="glass-card p-6">
          <h3 className="font-bold text-gray-900 dark:text-white mb-4">Weekly Trend</h3>
          <ResponsiveContainer width="100%" height={240}>
            <LineChart data={emotionTrendData}>
              <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.05)" />
              <XAxis dataKey="day" tick={{ fontSize: 12, fill: '#9ca3af' }} axisLine={false} tickLine={false} />
              <YAxis tick={{ fontSize: 12, fill: '#9ca3af' }} axisLine={false} tickLine={false} />
              <Tooltip contentStyle={{ background: 'rgba(17,24,39,0.9)', border: '1px solid rgba(255,255,255,0.1)', borderRadius: '12px', color: '#fff' }} />
              <Line type="monotone" dataKey="stress" stroke="#f97316" strokeWidth={2} dot={false} />
              <Line type="monotone" dataKey="anxiety" stroke="#eab308" strokeWidth={2} dot={false} />
              <Line type="monotone" dataKey="positive" stroke="#22c55e" strokeWidth={2} dot={false} />
              <Line type="monotone" dataKey="motivation" stroke="#6366f1" strokeWidth={2} dot={false} />
            </LineChart>
          </ResponsiveContainer>
        </div>
      </div>
    </DashboardLayout>
  )
}
