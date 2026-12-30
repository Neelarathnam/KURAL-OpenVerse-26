import { useState } from 'react'
import { Link, useLocation } from 'react-router-dom'
import { Brain, Sun, Moon, Menu, X } from 'lucide-react'
import { useTheme } from '../App'

export default function Navbar() {
  const { dark, setDark } = useTheme()
  const [open, setOpen] = useState(false)
  const loc = useLocation()

  const links = [
    { to: '/', label: 'Home' },
    { to: '/demo', label: 'Demo' },
    { to: '/ai-transparency', label: 'Transparency' },
    { to: '/dashboard', label: 'Dashboard' },
    { to: '/about', label: 'About' },
  ]

  return (
    <nav className="fixed top-4 left-1/2 -translate-x-1/2 z-50 w-[95%] max-w-6xl">
      <div className="glass rounded-2xl px-6 py-3 flex items-center justify-between shadow-2xl shadow-indigo-500/10">
        <Link to="/" className="flex items-center gap-2">
          <div className="w-8 h-8 rounded-lg gradient-bg flex items-center justify-center">
            <Brain size={18} className="text-white" />
          </div>
          <span className="text-xl font-bold gradient-text">KURAL</span>
        </Link>

        <div className="hidden md:flex items-center gap-1">
          {links.map(l => (
            <Link key={l.to} to={l.to}
              className={`px-4 py-2 rounded-lg text-sm font-medium transition-all duration-200 ${
                loc.pathname === l.to
                  ? 'text-indigo-600 dark:text-indigo-400 bg-indigo-50 dark:bg-indigo-500/10'
                  : 'text-gray-600 dark:text-gray-400 hover:text-indigo-600 dark:hover:text-indigo-400'
              }`}>{l.label}</Link>
          ))}
        </div>

        <div className="flex items-center gap-3">
          <button onClick={() => setDark(!dark)}
            className="p-2 rounded-lg glass hover:bg-indigo-50 dark:hover:bg-indigo-500/10 transition-all">
            {dark ? <Sun size={18} className="text-yellow-400" /> : <Moon size={18} className="text-indigo-600" />}
          </button>
          <Link to="/login" className="hidden md:block px-4 py-2 text-sm font-medium text-gray-600 dark:text-gray-400 hover:text-indigo-600 dark:hover:text-indigo-400 transition-all">Login</Link>
          <Link to="/register" className="hidden md:block btn-primary !px-4 !py-2 !text-sm">Register</Link>
          <button className="md:hidden p-2" onClick={() => setOpen(!open)}>
            {open ? <X size={20} /> : <Menu size={20} />}
          </button>
        </div>
      </div>

      {open && (
        <div className="md:hidden mt-2 glass rounded-2xl p-4 flex flex-col gap-2">
          {links.map(l => (
            <Link key={l.to} to={l.to} onClick={() => setOpen(false)}
              className="px-4 py-2 rounded-lg text-sm font-medium text-gray-600 dark:text-gray-400 hover:bg-indigo-50 dark:hover:bg-indigo-500/10">
              {l.label}
            </Link>
          ))}
          <div className="flex gap-2 pt-2 border-t border-white/10">
            <Link to="/login" className="flex-1 text-center px-4 py-2 text-sm font-medium glass rounded-lg">Login</Link>
            <Link to="/register" className="flex-1 text-center btn-primary !px-4 !py-2 !text-sm">Register</Link>
          </div>
        </div>
      )}
    </nav>
  )
}
