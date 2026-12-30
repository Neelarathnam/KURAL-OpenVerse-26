import { useEffect, useState } from 'react'
import DashboardLayout from '../components/DashboardLayout'
import { PieChart, Pie, Cell, BarChart, Bar, XAxis, YAxis, Tooltip, CartesianGrid, ResponsiveContainer, LineChart, Line } from 'recharts'
import { Users, Activity, AlertTriangle, Shield } from 'lucide-react'
import { api } from '../api/client'

const COLORS = ['#6366f1', '#f97316', '#22c55e', '#eab308', '#3b82f6', '#ef4444']

export default function AdminDashboard() {
  const [stats, setStats] = useState(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    api.getAdminStats()
      .then(setStats)
      .catch(() => {})
      .finally(() => setLoading(false))
  }, [])

  if (loading || !stats) {
    return <DashboardLayout><div className="p-6 text-gray-400">Loading admin dashboard...</div></DashboardLayout>
  }

  const emotionDistribution = (stats.common_emotions || []).map((e, i) => ({
    name: e.name,
    value: e.value,
    color: COLORS[i % COLORS.length],
  }))

  const burnoutTrend = (stats.weekly_reports || []).map(w => ({
    week: w.week,
    risk: Math.round(w.burnout * 100),
    conversations: w.conversations,
  }))

  return (
    <DashboardLayout>
      <div className="p-6 space-y-6">
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-2xl font-bold text-gray-900 dark:text-white">Admin Dashboard</h1>
            <p className="text-gray-500 dark:text-gray-400 text-sm mt-1">
              Institution-level analytics · Pipeline: {stats.pipeline_mode}
            </p>
          </div>
          <div className="flex items-center gap-2 px-4 py-2 rounded-xl glass border border-indigo-500/30">
            <Shield size={16} className="text-indigo-400" />
            <span className="text-sm text-indigo-400 font-medium">Admin View</span>
          </div>
        </div>

        <div className="grid grid-cols-2 lg:grid-cols-3 gap-4">
          {[
            { icon: Users, label: 'Total Students', value: stats.total_students, sub: 'Enrolled', color: 'gradient-bg' },
            { icon: Activity, label: 'Active Users', value: stats.active_users, sub: 'This week', color: 'bg-green-500' },
            { icon: AlertTriangle, label: 'Avg Burnout', value: `${Math.round(stats.avg_burnout * 100)}%`, sub: 'Institution avg', color: 'bg-yellow-500' },
          ].map(({ icon: Icon, label, value, sub, color }) => (
            <div key={label} className="glass-card p-5 flex items-start gap-4">
              <div className={`w-12 h-12 rounded-xl ${color} flex items-center justify-center flex-shrink-0`}>
                <Icon size={22} className="text-white" />
              </div>
              <div>
                <div className="text-2xl font-bold text-gray-900 dark:text-white">{value}</div>
                <div className="text-sm text-gray-500 dark:text-gray-400">{label}</div>
                <div className="text-xs text-indigo-500 mt-0.5">{sub}</div>
              </div>
            </div>
          ))}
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
            <h3 className="font-bold text-gray-900 dark:text-white mb-4">Weekly Burnout Trend</h3>
            <ResponsiveContainer width="100%" height={200}>
              <LineChart data={burnoutTrend}>
                <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.05)" />
                <XAxis dataKey="week" tick={{ fontSize: 12, fill: '#9ca3af' }} axisLine={false} tickLine={false} />
                <YAxis tick={{ fontSize: 12, fill: '#9ca3af' }} axisLine={false} tickLine={false} />
                <Tooltip contentStyle={{ background: 'rgba(17,24,39,0.9)', border: '1px solid rgba(255,255,255,0.1)', borderRadius: '12px', color: '#fff' }} />
                <Line type="monotone" dataKey="risk" stroke="#f97316" strokeWidth={2} name="Burnout %" />
              </LineChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="glass-card p-6">
          <h3 className="font-bold text-gray-900 dark:text-white mb-4">High-Risk Students</h3>
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead>
                <tr className="text-gray-500 text-left">
                  <th className="pb-3">Student ID</th>
                  <th className="pb-3">Department</th>
                  <th className="pb-3">Risk Level</th>
                  <th className="pb-3">Stress</th>
                </tr>
              </thead>
              <tbody>
                {(stats.high_risk || []).map(s => (
                  <tr key={s.id} className="border-t border-white/5">
                    <td className="py-3 text-gray-200">{s.id}</td>
                    <td className="py-3 text-gray-400">{s.dept}</td>
                    <td className="py-3"><span className="px-2 py-1 rounded-full bg-orange-500/10 text-orange-400 text-xs">{s.risk}</span></td>
                    <td className="py-3 text-gray-300">{Math.round(s.stress * 100)}%</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </DashboardLayout>
  )
}
