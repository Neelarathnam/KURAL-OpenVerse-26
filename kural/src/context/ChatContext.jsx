import { createContext, useContext, useState, useCallback, useRef } from 'react'
import { api } from '../api/client'

const ChatContext = createContext(null)

const WELCOME_MSG = {
  id: 'welcome',
  role: 'assistant',
  content: "Hello! I'm KURAL, your emotional wellness companion. How are you feeling today?",
  emotion: 'neutral',
  time: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
}

function formatTime(ts) {
  if (!ts) return new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
  return new Date(ts).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
}

export function ChatProvider({ children }) {
  const [conversations, setConversations] = useState([])
  const [activeConvId, setActiveConvId] = useState(null)
  const [messages, setMessages] = useState([WELCOME_MSG])
  const [session, setSession] = useState(null)
  const [typing, setTyping] = useState(false)
  const [error, setError] = useState(null)
  const [pipelineMode, setPipelineMode] = useState('heuristic')
  // analyses: { [assistantMsgId]: MessageAnalysis }
  const [analyses, setAnalyses] = useState({})
  const loadedRef = useRef(false)

  const loadConversations = useCallback(() => {
    return api.getConversations().then(setConversations).catch(() => {})
  }, [])

  const init = useCallback(() => {
    if (loadedRef.current) return
    loadedRef.current = true
    api.getModelStatus().then(s => setPipelineMode(s.pipeline_mode)).catch(() => {})
    loadConversations()
  }, [loadConversations])

  const openConversation = useCallback(async (conv) => {
    setActiveConvId(conv.id)
    setSession(null)
    setError(null)
    setAnalyses({})
    try {
      const [msgs, analysesMap] = await Promise.all([
        api.getConversationMessages(conv.id),
        api.getConversationAnalyses(conv.id).catch(() => ({})),
      ])
      setMessages(msgs.length
        ? msgs.map(m => ({ id: m.id, role: m.role, content: m.content, emotion: m.emotion, time: formatTime(m.timestamp) }))
        : [WELCOME_MSG]
      )
      const map = analysesMap || {}
      setAnalyses(map)
      // Restore session panel from the latest stored analysis
      const allAnalyses = Object.values(map)
      if (allAnalyses.length > 0) {
        const latest = allAnalyses.reduce((a, b) =>
          (a.interaction_number ?? 0) >= (b.interaction_number ?? 0) ? a : b
        )
        setSession({
          emotion: { emotion: latest.emotion, confidence: latest.confidence, classifier: 'roberta', probabilities: {} },
          emotional_state: latest.vector,
          burnout: { level: latest.burnout_risk, score: latest.burnout_score, forecast_7d: null },
          explanations: latest.explanations || [],
          pipeline_mode: 'roberta',
        })
      }
    } catch {
      setMessages([WELCOME_MSG])
    }
  }, [])

  const newConversation = useCallback(() => {
    setActiveConvId(null)
    setMessages([WELCOME_MSG])
    setSession(null)
    setError(null)
    setAnalyses({})
  }, [])

  const send = useCallback(async (text, onRefreshDashboard) => {
    if (!text.trim() || typing) return
    setError(null)
    setTyping(true)
    const optimistic = { id: `tmp-${Date.now()}`, role: 'user', content: text, time: formatTime() }
    setMessages(prev => [...prev, optimistic])
    try {
      const res = await api.chat(text, activeConvId)
      setActiveConvId(res.conversation_id)
      setSession(res)
      setPipelineMode(res.pipeline_mode)
      // Store the new analysis keyed by assistant message id
      if (res.message_analysis) {
        setAnalyses(prev => ({ ...prev, [res.message_analysis.id]: res.message_analysis }))
      }
      onRefreshDashboard?.()
      loadConversations()
      setMessages(prev => [
        ...prev.filter(m => m.id !== optimistic.id),
        { id: res.user_message.id, role: 'user', content: res.user_message.content, emotion: res.user_message.emotion, time: formatTime(res.user_message.timestamp) },
        { id: res.assistant_message.id, role: 'assistant', content: res.assistant_message.content, emotion: res.assistant_message.emotion, time: formatTime(res.assistant_message.timestamp) },
      ])
    } catch (err) {
      setError(err.message)
      setMessages(prev => prev.filter(m => m.id !== optimistic.id))
    } finally {
      setTyping(false)
    }
  }, [typing, activeConvId, loadConversations])

  return (
    <ChatContext.Provider value={{
      conversations, activeConvId, messages, session, typing, error, pipelineMode, analyses,
      init, loadConversations, openConversation, newConversation, send,
    }}>
      {children}
    </ChatContext.Provider>
  )
}

export function useChat() {
  const ctx = useContext(ChatContext)
  if (!ctx) throw new Error('useChat must be used within ChatProvider')
  return ctx
}
