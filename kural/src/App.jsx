import { BrowserRouter, Routes, Route } from 'react-router-dom'
import { useState, createContext, useContext } from 'react'
import { AuthProvider } from './context/AuthContext'
import { DashboardProvider } from './hooks/useDashboard'
import { ChatProvider } from './context/ChatContext'
import ProtectedRoute from './components/ProtectedRoute'
import Landing from './pages/Landing'
import Login from './pages/Login'
import Register from './pages/Register'
import StudentDashboard from './pages/StudentDashboard'
import ChatPage from './pages/ChatPage'
import EmotionAnalysis from './pages/EmotionAnalysis'
import EmotionDrift from './pages/EmotionDrift'
import BurnoutPrediction from './pages/BurnoutPrediction'
import ExplainableAI from './pages/ExplainableAI'
import Recommendations from './pages/Recommendations'
import Analytics from './pages/Analytics'
import AdminDashboard from './pages/AdminDashboard'
import About from './pages/About'
import DemoMode from './pages/DemoMode'
import AITransparency from './pages/AITransparency'

export const ThemeContext = createContext()
export const useTheme = () => useContext(ThemeContext)

function Protected({ children, adminOnly }) {
  return (
    <ProtectedRoute adminOnly={adminOnly}>
      <DashboardProvider>
        <ChatProvider>
          {children}
        </ChatProvider>
      </DashboardProvider>
    </ProtectedRoute>
  )
}

export default function App() {
  const [dark, setDark] = useState(false)
  return (
    <ThemeContext.Provider value={{ dark, setDark }}>
      <div className={dark ? 'dark' : ''}>
        <AuthProvider>
          <BrowserRouter>
            <Routes>
              <Route path="/" element={<Landing />} />
              <Route path="/demo" element={<DemoMode />} />
              <Route path="/ai-transparency" element={<AITransparency />} />
              <Route path="/login" element={<Login />} />
              <Route path="/register" element={<Register />} />
              <Route path="/dashboard" element={<Protected><StudentDashboard /></Protected>} />
              <Route path="/chat" element={<Protected><ChatPage /></Protected>} />
              <Route path="/emotion-analysis" element={<Protected><EmotionAnalysis /></Protected>} />
              <Route path="/emotion-drift" element={<Protected><EmotionDrift /></Protected>} />
              <Route path="/burnout" element={<Protected><BurnoutPrediction /></Protected>} />
              <Route path="/explainable-ai" element={<Protected><ExplainableAI /></Protected>} />
              <Route path="/recommendations" element={<Protected><Recommendations /></Protected>} />
              <Route path="/analytics" element={<Protected><Analytics /></Protected>} />
              <Route path="/admin" element={<Protected adminOnly><AdminDashboard /></Protected>} />
              <Route path="/about" element={<About />} />
            </Routes>
          </BrowserRouter>
        </AuthProvider>
      </div>
    </ThemeContext.Provider>
  )
}
