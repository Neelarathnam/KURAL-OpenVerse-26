import { useEffect, useState } from 'react'
import DashboardLayout from '../components/DashboardLayout'
import { RadarChart, Radar, PolarGrid, PolarAngleAxis, ResponsiveContainer, LineChart, Line, XAxis, YAxis, Tooltip, CartesianGrid, AreaChart, Area } from 'recharts'
import { Brain, MessageSquare, TrendingUp, AlertTriangle, Lightbulb, ChevronRight, Smile, Zap } from 'lucide-react'
import { useAuth } from '../context/AuthContext'
import { useDashboard, emotionalStateToRadar, weeklyTrendToChart, formatEmotion } from '../hooks/useDashboard'
import { api } from '../api/client'
import { Link } from 'react-router-dom'

const riskColor = { Low: 'text-green-400', Mild: 'text-yellow-400', Moderate: 'text-orange-400', High: 'text-red-400' }
const riskBg = { Low: 'bg-green-500/10', Mild: 'bg-yellow-500/10', Moderate: 'bg-orange-500/10', High: 'bg-red-500/10' }

function StatCard({ icon: Icon, label, value, sub, color }) {
  return (
    <div className="glass-card p-5 flex items-start gap-4">
      <div className={`w-12 h-12 rounded-xl ${color} flex items-center justify-center flex-shrink-0`}>
        <Icon size={22} className="text-white" />
      </div>
      <div>
        <div className="text-2xl font-bold text-gray-900 dark:text-white">{value}</div>
        <div className="text-sm text-gray-500 dark:text-gray-400">{label}</div>
        {sub && <div className="text-xs text-indigo-500 mt-0.5">{sub}</div>}
      </div>
    </div>
  )
}

export default function StudentDashboard() {
  const { user } = useAuth()
  const { data, loading } = useDashboard()
  const [conversations, setConversations] = useState([])

  useEffect(() => {
    api.getConversations().then(setConversations).catch(() => {})
  }, [])

  if (loading || !data) {
    return (
      <DashboardLayout>
        <div className="p-6 flex items-center justify-center min-h-[50vh] text-gray-400">Loading dashboard...</div>
      </DashboardLayout>
    )
  }

  const burnoutRisk = data.burnout_level
  const burnoutScore = Math.round(data.current_burnout_score * 100)
  const radarData = emotionalStateToRadar(data.emotional_state)
  const emotionTrendData = weeklyTrendToChart(data.weekly_trend)
  const topRec = data.recommendations?.[0]

  return (
    <DashboardLayout>
      <div className="p-6 space-y-6">
        <div className="glass-card p-6 flex flex-col md:flex-row items-start md:items-center justify-between gap-4">
          <div>
            <h1 className="text-2xl font-bold text-gray-900 dark:text-white">Welcome back, {user?.name?.split(' ')[0] || 'Student'} 👋</h1>
            <p className="text-gray-500 dark:text-gray-400 text-sm mt-1">Here's your emotional wellness overview for today.</p>
          </div>
          <div className="flex items-center gap-3">
            <div className="px-4 py-2 rounded-xl bg-indigo-50 dark:bg-indigo-500/10 text-indigo-600 dark:text-indigo-400 text-sm font-medium">
              {new Date().toLocaleDateString('en-US', { month: 'short', day: 'numeric', year: 'numeric' })}
            </div>
            <div className="w-10 h-10 rounded-xl gradient-bg flex items-center justify-center">
              <Brain size={18} className="text-white" />
            </div>
          </div>
        </div>

        <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
          <StatCard icon={Smile} label="Emotion Today" value={formatEmotion(data.last_emotion) || 'Neutral'} sub="From latest session" color="gradient-bg" />
          <StatCard icon={Zap} label="Burnout Score" value={`${burnoutScore}%`} sub={burnoutRisk} color="bg-violet-500" />
          <StatCard icon={MessageSquare} label="Conversations" value={String(data.conversation_count)} sub="Total sessions" color="bg-cyan-500" />
          <StatCard icon={AlertTriangle} label="Burnout Risk" value={burnoutRisk} sub={`Score: ${burnoutScore}/100`} color="bg-yellow-500" />
        </div>

        {topRec && (
          <div className="glass-card p-5 flex items-start gap-4 border-l-4 border-indigo-500">
            <div className="w-10 h-10 rounded-xl bg-indigo-500/10 flex items-center justify-center flex-shrink-0">
              <Lightbulb size={20} className="text-indigo-500" />
            </div>
            <div className="flex-1">
              <div className="text-xs text-indigo-500 font-medium mb-1">TODAY'S RECOMMENDATION</div>
              <div className="font-semibold text-gray-900 dark:text-white">{topRec.title}</div>
              <div className="text-sm text-gray-500 dark:text-gray-400 mt-1">{topRec.description}</div>
            </div>
            <ChevronRight size={18} className="text-gray-400 flex-shrink-0 mt-1" />
          </div>
        )}

        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          <div className="lg:col-span-2 glass-card p-6">
            <h3 className="font-bold text-gray-900 dark:text-white mb-4">Weekly Emotional Trend</h3>
            <ResponsiveContainer width="100%" height={220}>
              <AreaChart data={emotionTrendData}>
                <defs>
                  <linearGradient id="stress" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%" stopColor="#f97316" stopOpacity={0.3} />
                    <stop offset="95%" stopColor="#f97316" stopOpacity={0} />
                  </linearGradient>
                  <linearGradient id="positive" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%" stopColor="#22c55e" stopOpacity={0.3} />
                    <stop offset="95%" stopColor="#22c55e" stopOpacity={0} />
                  </linearGradient>
                </defs>
                <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.05)" />
                <XAxis dataKey="day" tick={{ fontSize: 12, fill: '#9ca3af' }} axisLine={false} tickLine={false} />
                <YAxis tick={{ fontSize: 12, fill: '#9ca3af' }} axisLine={false} tickLine={false} />
                <Tooltip contentStyle={{ background: 'rgba(17,24,39,0.9)', border: '1px solid rgba(255,255,255,0.1)', borderRadius: '12px', color: '#fff' }} />
                <Area type="monotone" dataKey="stress" stroke="#f97316" fill="url(#stress)" strokeWidth={2} name="Stress" />
                <Area type="monotone" dataKey="positive" stroke="#22c55e" fill="url(#positive)" strokeWidth={2} name="Positive" />
                <Area type="monotone" dataKey="motivation" stroke="#6366f1" strokeWidth={2} fill="none" name="Motivation" />
              </AreaChart>
            </ResponsiveContainer>
          </div>

          <div className="glass-card p-6">
            <h3 className="font-bold text-gray-900 dark:text-white mb-4">7D Emotional State</h3>
            <ResponsiveContainer width="100%" height={220}>
              <RadarChart data={radarData}>
                <PolarGrid stroke="rgba(255,255,255,0.1)" />
                <PolarAngleAxis dataKey="dimension" tick={{ fontSize: 10, fill: '#9ca3af' }} />
                <Radar dataKey="value" stroke="#6366f1" fill="#6366f1" fillOpacity={0.2} strokeWidth={2} />
              </RadarChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          <div className="glass-card p-6">
            <h3 className="font-bold text-gray-900 dark:text-white mb-4">Burnout Risk Gauge</h3>
            <div className="flex items-center justify-center">
              <div className="relative w-48 h-48">
                <svg viewBox="0 0 200 200" className="w-full h-full -rotate-90">
                  <circle cx="100" cy="100" r="80" fill="none" stroke="rgba(255,255,255,0.05)" strokeWidth="16" />
                  <circle cx="100" cy="100" r="80" fill="none"
                    stroke="url(#burnoutGrad)" strokeWidth="16"
                    strokeDasharray={`${(burnoutScore / 100) * 502} 502`}
                    strokeLinecap="round" />
                  <defs>
                    <linearGradient id="burnoutGrad" x1="0%" y1="0%" x2="100%" y2="0%">
                      <stop offset="0%" stopColor="#22c55e" />
                      <stop offset="50%" stopColor="#eab308" />
                      <stop offset="100%" stopColor="#ef4444" />
                    </linearGradient>
                  </defs>
                </svg>
                <div className="absolute inset-0 flex flex-col items-center justify-center">
                  <div className="text-3xl font-black text-gray-900 dark:text-white">{burnoutScore}</div>
                  <div className={`text-sm font-semibold ${riskColor[burnoutRisk]}`}>{burnoutRisk} Risk</div>
                </div>
              </div>
            </div>
            <div className="flex justify-between mt-4 text-xs text-gray-500">
              {['Low', 'Mild', 'Moderate', 'High'].map(r => (
                <span key={r} className={`px-2 py-1 rounded-full ${burnoutRisk === r ? `${riskBg[r]} ${riskColor[r]} font-semibold` : ''}`}>{r}</span>
              ))}
            </div>
          </div>

          <div className="glass-card p-6">
            <h3 className="font-bold text-gray-900 dark:text-white mb-4 flex items-center gap-2">
              <TrendingUp size={18} /> Emotion Drift
            </h3>
            <p className="text-sm text-gray-500 mb-4">Recent emotional trajectory from your conversations.</p>
            {(data.drift_timeline || []).slice(-5).map((d, i) => (
              <div key={i} className="flex justify-between text-sm py-2 border-b border-white/5 last:border-0">
                <span className="text-gray-400">{d.date || d.day}</span>
                <span className="text-gray-200">{d.dominant}</span>
              </div>
            ))}
            {!data.drift_timeline?.length && (
              <p className="text-sm text-gray-500">Start chatting to build your drift timeline.</p>
            )}
          </div>
        </div>

        <div className="glass-card p-6">
          <div className="flex items-center justify-between mb-4">
            <h3 className="font-bold text-gray-900 dark:text-white">Recent Conversations</h3>
            <Link to="/chat" className="text-sm text-indigo-500 hover:text-indigo-400 flex items-center gap-1">View all <ChevronRight size={14} /></Link>
          </div>
          <div className="space-y-3">
            {conversations.length ? conversations.slice(0, 5).map(c => (
              <div key={c.id} className="p-3 rounded-xl hover:bg-gray-50 dark:hover:bg-white/5 transition-all cursor-pointer">
                <div className="flex items-center gap-4">
                  <div className="w-10 h-10 rounded-xl gradient-bg flex items-center justify-center flex-shrink-0">
                    <MessageSquare size={16} className="text-white" />
                  </div>
                  <div className="flex-1 min-w-0">
                    <div className="text-sm font-medium text-gray-900 dark:text-white truncate">{c.preview || 'Conversation'}</div>
                    <div className="text-xs text-gray-500 dark:text-gray-400">{c.time}</div>
                  </div>
                  <div className="flex items-center gap-2 flex-shrink-0">
                    {c.emotion && (
                      <span className="px-2 py-1 rounded-full bg-indigo-500/10 text-indigo-500 text-xs font-medium">{formatEmotion(c.emotion)}</span>
                    )}
                    {c.drift_state && (
                      <span className="px-2 py-1 rounded-full bg-orange-500/10 text-orange-400 text-xs font-medium">⟳ {c.drift_state}</span>
                    )}
                  </div>
                </div>
                {c.vector && (
                  <div className="mt-2 grid grid-cols-7 gap-1">
                    {Object.entries(c.vector).map(([dim, val]) => (
                      <div key={dim} className="flex flex-col items-center gap-0.5">
                        <div className="w-full bg-white/5 rounded-full h-1.5">
                          <div
                            className="h-1.5 rounded-full"
                            style={{
                              width: `${Math.round(val * 100)}%`,
                              background: ['Stress','Anxiety','Depressive Affect'].includes(dim) ? '#f97316' : '#6366f1'
                            }}
                          />
                        </div>
                        <span className="text-[9px] text-gray-500 truncate w-full text-center" title={dim}>
                          {dim.split(' ')[0]}
                        </span>
                        <span className="text-[9px] text-gray-400">{Number(val).toFixed(2)}</span>
                      </div>
                    ))}
                  </div>
                )}
              </div>
            )) : (
              <p className="text-sm text-gray-500">No conversations yet. <Link to="/chat" className="text-indigo-500">Start chatting</Link></p>
            )}
          </div>
        </div>
      </div>
    </DashboardLayout>
  )
}
