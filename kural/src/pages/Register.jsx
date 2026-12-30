import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { Brain, Eye, EyeOff, Mail, Lock, User, Building, BookOpen, ArrowRight } from 'lucide-react'
import { useTheme } from '../App'
import { Sun, Moon } from 'lucide-react'
import { useAuth } from '../context/AuthContext'

export default function Register() {
  const [show, setShow] = useState(false)
  const [form, setForm] = useState({ name: '', email: '', college: '', department: '', password: '', confirm: '' })
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)
  const { dark, setDark } = useTheme()
  const { register } = useAuth()
  const navigate = useNavigate()

  const set = (key) => (e) => setForm(f => ({ ...f, [key]: e.target.value }))

  const handleSubmit = async (e) => {
    e.preventDefault()
    if (form.password !== form.confirm) {
      setError('Passwords do not match')
      return
    }
    setError('')
    setLoading(true)
    try {
      await register({
        name: form.name,
        email: form.email,
        password: form.password,
        college: form.college || undefined,
        department: form.department || undefined,
      })
      navigate('/dashboard')
    } catch (err) {
      setError(err.message || 'Registration failed')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="min-h-screen flex bg-white dark:bg-gray-950">
      <div className="hidden lg:flex flex-1 relative overflow-hidden">
        <div className="absolute inset-0 bg-gradient-to-br from-violet-600 via-indigo-600 to-cyan-600 opacity-90" />
        <div className="relative z-10 flex flex-col items-center justify-center p-12 text-white text-center">
          <div className="w-20 h-20 rounded-2xl bg-white/20 backdrop-blur-xl flex items-center justify-center mb-6">
            <Brain size={40} className="text-white" />
          </div>
          <h1 className="text-4xl font-black mb-4">Join KURAL</h1>
          <p className="text-lg font-light opacity-90 mb-8">Start your emotional wellness journey today.</p>
        </div>
      </div>

      <div className="flex-1 flex items-center justify-center p-8 overflow-y-auto">
        <div className="w-full max-w-md">
          <div className="flex items-center justify-between mb-8">
            <Link to="/" className="flex items-center gap-2 lg:hidden">
              <div className="w-8 h-8 rounded-lg gradient-bg flex items-center justify-center">
                <Brain size={16} className="text-white" />
              </div>
              <span className="font-bold gradient-text">KURAL</span>
            </Link>
            <button onClick={() => setDark(!dark)} className="ml-auto p-2 rounded-lg glass">
              {dark ? <Sun size={18} className="text-yellow-400" /> : <Moon size={18} className="text-indigo-600" />}
            </button>
          </div>

          <h2 className="text-3xl font-black text-gray-900 dark:text-white mb-2">Create account</h2>
          <p className="text-gray-500 dark:text-gray-400 mb-8">Join KURAL and understand your emotions better.</p>

          <form onSubmit={handleSubmit} className="space-y-4">
            {[
              { icon: User, key: 'name', placeholder: 'Full Name', type: 'text' },
              { icon: Mail, key: 'email', placeholder: 'Email Address', type: 'email' },
              { icon: Building, key: 'college', placeholder: 'College / University', type: 'text' },
              { icon: BookOpen, key: 'department', placeholder: 'Department', type: 'text' },
            ].map(({ icon: Icon, key, placeholder, type }) => (
              <div key={key} className="relative">
                <Icon size={18} className="absolute left-4 top-1/2 -translate-y-1/2 text-gray-400" />
                <input type={type} placeholder={placeholder} value={form[key]} onChange={set(key)} required={key === 'name' || key === 'email'}
                  className="w-full pl-12 pr-4 py-3.5 rounded-xl glass-card text-sm text-gray-900 dark:text-white placeholder-gray-400 outline-none focus:ring-2 focus:ring-indigo-500/50 transition-all" />
              </div>
            ))}

            <div className="relative">
              <Lock size={18} className="absolute left-4 top-1/2 -translate-y-1/2 text-gray-400" />
              <input type={show ? 'text' : 'password'} placeholder="Password" value={form.password} onChange={set('password')} required minLength={4}
                className="w-full pl-12 pr-12 py-3.5 rounded-xl glass-card text-sm text-gray-900 dark:text-white placeholder-gray-400 outline-none focus:ring-2 focus:ring-indigo-500/50 transition-all" />
              <button type="button" onClick={() => setShow(!show)} className="absolute right-4 top-1/2 -translate-y-1/2 text-gray-400">
                {show ? <EyeOff size={18} /> : <Eye size={18} />}
              </button>
            </div>

            <div className="relative">
              <Lock size={18} className="absolute left-4 top-1/2 -translate-y-1/2 text-gray-400" />
              <input type="password" placeholder="Confirm Password" value={form.confirm} onChange={set('confirm')} required
                className="w-full pl-12 pr-4 py-3.5 rounded-xl glass-card text-sm text-gray-900 dark:text-white placeholder-gray-400 outline-none focus:ring-2 focus:ring-indigo-500/50 transition-all" />
            </div>

            {error && <p className="text-sm text-red-400">{error}</p>}

            <button type="submit" disabled={loading} className="btn-primary w-full flex items-center justify-center gap-2 disabled:opacity-60">
              {loading ? 'Creating account...' : <>Create Account <ArrowRight size={18} /></>}
            </button>
          </form>

          <p className="text-center text-sm text-gray-500 dark:text-gray-400 mt-6">
            Already have an account?{' '}
            <Link to="/login" className="text-indigo-500 hover:text-indigo-400 font-medium">Sign in</Link>
          </p>
        </div>
      </div>
    </div>
  )
}
