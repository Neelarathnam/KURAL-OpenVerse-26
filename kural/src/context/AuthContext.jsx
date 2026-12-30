import { createContext, useContext, useEffect, useState } from 'react'
import { api } from '../api/client'

const AuthContext = createContext(null)

export function AuthProvider({ children }) {
  const [user, setUser] = useState(() => {
    try {
      const stored = localStorage.getItem('kural_user')
      return stored ? JSON.parse(stored) : null
    } catch {
      return null
    }
  })
  const [loading, setLoading] = useState(!!api.getToken())

  useEffect(() => {
    if (!api.getToken()) {
      setLoading(false)
      return
    }
    api.me()
      .then(u => {
        setUser(u)
        localStorage.setItem('kural_user', JSON.stringify(u))
      })
      .catch(() => {
        api.logout()
        setUser(null)
      })
      .finally(() => setLoading(false))
  }, [])

  const login = async (email, password) => {
    const data = await api.login(email, password)
    setUser(data.user)
    localStorage.setItem('kural_user', JSON.stringify(data.user))
    return data.user
  }

  const register = async (form) => {
    const data = await api.register(form)
    setUser(data.user)
    localStorage.setItem('kural_user', JSON.stringify(data.user))
    return data.user
  }

  const logout = () => {
    api.logout()
    setUser(null)
  }

  return (
    <AuthContext.Provider value={{ user, loading, login, register, logout, isAdmin: user?.role === 'admin' }}>
      {children}
    </AuthContext.Provider>
  )
}

export function useAuth() {
  const ctx = useContext(AuthContext)
  if (!ctx) throw new Error('useAuth must be used within AuthProvider')
  return ctx
}
