import { Link, useLocation, useNavigate } from 'react-router-dom'
import { Brain, LayoutDashboard, MessageSquare, Activity, TrendingUp, Flame, Lightbulb, BarChart2, LogOut, Cpu, ChevronLeft, ChevronRight } from 'lucide-react'
import { useState } from 'react'
import { useTheme } from '../App'
import { Sun, Moon } from 'lucide-react'
import { useAuth } from '../context/AuthContext'

const items = [
  { to: '/dashboard', icon: LayoutDashboard, label: 'Dashboard' },
  { to: '/chat', icon: MessageSquare, label: 'Conversations' },
  { to: '/emotion-analysis', icon: Activity, label: 'Emotion Analysis' },
  { to: '/emotion-drift', icon: TrendingUp, label: 'Drift Analysis' },
  { to: '/burnout', icon: Flame, label: 'Burnout Prediction' },
  { to: '/recommendations', icon: Lightbulb, label: 'Recommendations' },
  { to: '/analytics', icon: BarChart2, label: 'Analytics' },
  { to: '/explainable-ai', icon: Cpu, label: 'Explainable AI' },

]

export default function Sidebar() {
  const loc = useLocation()
  const navigate = useNavigate()
  const [collapsed, setCollapsed] = useState(false)
  const { dark, setDark } = useTheme()
  const { logout, user } = useAuth()

  const handleLogout = () => {
    logout()
    navigate('/login')
  }

  return (
    <aside className={`${collapsed ? 'w-16' : 'w-64'} transition-all duration-300 flex-shrink-0 h-screen sticky top-0 flex flex-col glass-card rounded-none border-r border-gray-200/50 dark:border-white/5`}>
      <div className="p-4 flex items-center justify-between border-b border-gray-200/50 dark:border-white/5">
        {!collapsed && (
          <Link to="/" className="flex items-center gap-2">
            <div className="w-8 h-8 rounded-lg gradient-bg flex items-center justify-center">
              <Brain size={16} className="text-white" />
            </div>
            <span className="font-bold gradient-text">KURAL</span>
          </Link>
        )}
        <button onClick={() => setCollapsed(!collapsed)}
          className="p-1.5 rounded-lg hover:bg-indigo-50 dark:hover:bg-indigo-500/10 transition-all ml-auto">
          {collapsed ? <ChevronRight size={16} /> : <ChevronLeft size={16} />}
        </button>
      </div>

      <nav className="flex-1 p-3 flex flex-col gap-1 overflow-y-auto">
        {items.map(({ to, icon: Icon, label }) => (
          <Link key={to} to={to}
            className={`sidebar-item ${loc.pathname === to ? 'active' : ''} ${collapsed ? 'justify-center' : ''}`}
            title={collapsed ? label : ''}>
            <Icon size={18} className="flex-shrink-0" />
            {!collapsed && <span className="text-sm">{label}</span>}
          </Link>
        ))}
      </nav>

      <div className="p-3 border-t border-gray-200/50 dark:border-white/5 flex flex-col gap-1">
        <button onClick={() => setDark(!dark)}
          className={`sidebar-item ${collapsed ? 'justify-center' : ''}`}>
          {dark ? <Sun size={18} className="text-yellow-400 flex-shrink-0" /> : <Moon size={18} className="text-indigo-600 flex-shrink-0" />}
          {!collapsed && <span className="text-sm">{dark ? 'Light Mode' : 'Dark Mode'}</span>}
        </button>
        <button onClick={handleLogout} className={`sidebar-item text-red-500 hover:text-red-500 hover:bg-red-50 dark:hover:bg-red-500/10 ${collapsed ? 'justify-center' : ''}`}>
          <LogOut size={18} className="flex-shrink-0" />
          {!collapsed && <span className="text-sm">Logout</span>}
        </button>
        {!collapsed && user && (
          <div className="px-3 py-2 text-xs text-gray-500 truncate">{user.email}</div>
        )}
      </div>
    </aside>
  )
}
