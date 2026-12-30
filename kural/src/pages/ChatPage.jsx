import { useState, useRef, useEffect, useCallback } from 'react'
import DashboardLayout from '../components/DashboardLayout'
import { Send, Brain, Smile, Clock, Zap, TrendingUp, Plus, MessageSquare, ChevronLeft, ChevronDown, ChevronUp, Activity, Mic, MicOff, Volume2, VolumeX, Info } from 'lucide-react'
import { formatEmotion, useDashboard } from '../hooks/useDashboard'
import { useChat } from '../context/ChatContext'

// ── Voice hooks ───────────────────────────────────────────────────────────────
function useVoiceInput(onResult) {
  const [listening, setListening] = useState(false)
  const recRef = useRef(null)

  const start = useCallback(() => {
    const SR = window.SpeechRecognition || window.webkitSpeechRecognition
    if (!SR) return alert('Speech recognition not supported. Use Chrome.')
    const rec = new SR()
    rec.lang = 'en-US'
    rec.interimResults = false
    rec.onresult = e => onResult(e.results[0][0].transcript)
    rec.onend = () => setListening(false)
    rec.onerror = () => setListening(false)
    recRef.current = rec
    rec.start()
    setListening(true)
  }, [onResult])

  const stop = useCallback(() => {
    recRef.current?.stop()
    setListening(false)
  }, [])

  return { listening, start, stop }
}

function useVoiceOutput() {
  const [speaking, setSpeaking] = useState(false)
  const [enabled, setEnabled] = useState(true)

  const speak = useCallback((text) => {
    if (!enabled || !window.speechSynthesis) return
    window.speechSynthesis.cancel()
    const utt = new SpeechSynthesisUtterance(text)
    utt.lang = 'en-US'
    utt.rate = 0.95
    utt.pitch = 1.0
    utt.onstart = () => setSpeaking(true)
    utt.onend = () => setSpeaking(false)
    window.speechSynthesis.speak(utt)
  }, [enabled])

  const stop = useCallback(() => {
    window.speechSynthesis?.cancel()
    setSpeaking(false)
  }, [])

  return { speaking, enabled, setEnabled, speak, stop }
}

const DIMS = [
  { key: 'Stress',               neg: true  },
  { key: 'Anxiety',              neg: true  },
  { key: 'Depressive Affect',    neg: true  },
  { key: 'Positive Affect',      neg: false },
  { key: 'Cognitive Clarity',    neg: false },
  { key: 'Social Connectedness', neg: false },
  { key: 'Motivation',           neg: false },
]

function getVectorValue(state, key) {
  if (!state) return 0
  const direct = state[key]
  if (direct !== undefined) return direct
  return state[key.replace(/ /g, '_')] ?? 0
}

const emotionColors = {
  neutral:    'bg-gray-500/20 text-gray-400',
  stress:     'bg-orange-500/20 text-orange-400',
  joy:        'bg-green-500/20 text-green-400',
  anxiety:    'bg-yellow-500/20 text-yellow-400',
  sadness:    'bg-blue-500/20 text-blue-400',
  anger:      'bg-red-500/20 text-red-400',
  optimism:   'bg-indigo-500/20 text-indigo-400',
  loneliness: 'bg-purple-500/20 text-purple-400',
}

function DriftAnalysisPanel({ analysis }) {
  const [open, setOpen] = useState(false)
  if (!analysis) return null

  const isBaseline = analysis.interaction_number === 1
  const delta  = analysis.drift_delta || {}
  const vector = analysis.vector || {}

  return (
    <div className="mt-1.5">
      <button
        onClick={() => setOpen(v => !v)}
        className="flex items-center gap-1.5 text-xs text-indigo-400 hover:text-indigo-300 transition-colors"
      >
        <Activity size={11} />
        {isBaseline ? 'View Baseline Analysis' : 'View Drift Analysis'}
        {open ? <ChevronUp size={11} /> : <ChevronDown size={11} />}
      </button>

      {open && (
        <div className="mt-2 glass-card rounded-xl p-3 space-y-3 text-xs border border-indigo-500/20">
          {/* Header */}
          <div className="flex items-center justify-between flex-wrap gap-1">
            <span className={`px-2 py-0.5 rounded-full font-medium ${emotionColors[analysis.emotion?.toLowerCase()] || emotionColors.neutral}`}>
              {formatEmotion(analysis.emotion)}
            </span>
            <span className="text-gray-500">{Math.round(analysis.confidence * 100)}% confidence</span>
            <span className="text-gray-500">Interaction #{analysis.interaction_number}</span>
          </div>

          {/* Baseline notice */}
          {isBaseline && (
            <div className="text-xs text-indigo-300 bg-indigo-500/10 rounded-lg px-2 py-1.5">
              Emotional baseline established. Drift analysis begins from Interaction #2.
            </div>
          )}

          {/* 7D Vector + drift delta */}
          <div>
            <div className="text-gray-500 font-medium uppercase tracking-wide mb-1.5">7D Vector{isBaseline ? ' (Baseline)' : ' & Drift'}</div>
            {DIMS.map(({ key, neg }) => {
              const val  = getVectorValue(vector, key)
              const pct  = Math.round(val * 100)
              const d    = getVectorValue(delta, key)
              const sign = d > 0.001 ? '+' : ''
              const dColor = neg
                ? (d > 0.001 ? 'text-red-400' : d < -0.001 ? 'text-green-400' : 'text-gray-500')
                : (d > 0.001 ? 'text-green-400' : d < -0.001 ? 'text-red-400' : 'text-gray-500')
              return (
                <div key={key} className="mb-1">
                  <div className="flex justify-between mb-0.5">
                    <span className="text-gray-400 w-32 truncate">{key}</span>
                    <div className="flex items-center gap-2">
                      {isBaseline ? (
                        <span className="text-indigo-400 text-[10px]">Baseline</span>
                      ) : (
                        <span className={dColor}>
                          {Math.abs(d) > 0.001 ? `${sign}${d.toFixed(2)}` : '—'}
                        </span>
                      )}
                      <span className="font-semibold text-gray-300 w-10 text-right">{val.toFixed(2)}</span>
                    </div>
                  </div>
                  <div className="w-full bg-gray-200 dark:bg-white/5 rounded-full h-1">
                    <div className="h-1 rounded-full transition-all" style={{
                      width: `${pct}%`,
                      background: neg
                        ? (pct > 60 ? '#ef4444' : pct > 40 ? '#f97316' : '#6b7280')
                        : (pct > 60 ? '#22c55e' : pct > 40 ? '#6366f1' : '#6b7280'),
                    }} />
                  </div>
                </div>
              )
            })}
          </div>

          {/* Burnout */}
          <div className="flex items-center justify-between pt-1 border-t border-white/5">
            <span className="text-gray-500">Burnout Score</span>
            <span className="font-semibold text-gray-200">{Math.round(analysis.burnout_score * 100)}/100</span>
          </div>
          <div className="flex items-center justify-between">
            <span className="text-gray-500">Burnout Risk</span>
            <span className={`font-semibold ${
              analysis.burnout_risk === 'High'     ? 'text-red-400'    :
              analysis.burnout_risk === 'Moderate' ? 'text-orange-400' :
              analysis.burnout_risk === 'Mild'     ? 'text-yellow-400' : 'text-green-400'
            }`}>{analysis.burnout_risk}</span>
          </div>

          {/* Recommendation */}
          {analysis.recommendation && (
            <div className="pt-1 border-t border-white/5">
              <div className="text-gray-500 mb-0.5">Top Recommendation</div>
              <p className="text-gray-300">{analysis.recommendation}</p>
            </div>
          )}

          {/* XAI explanations */}
          {analysis.explanations?.length > 0 && (
            <div className="pt-1 border-t border-white/5 space-y-1.5">
              <div className="text-gray-500 font-medium uppercase tracking-wide">Explanation</div>
              {analysis.explanations.slice(0, 2).map((ex, i) => (
                <div key={i} className="border-l-2 border-indigo-500/40 pl-2">
                  <div className="text-indigo-400 font-medium">{ex.title}</div>
                  <p className="text-gray-400 leading-relaxed">{ex.body}</p>
                </div>
              ))}
            </div>
          )}
        </div>
      )}
    </div>
  )
}

export default function ChatPage() {
  const { conversations, activeConvId, messages, session, typing, error, pipelineMode, analyses,
    init, openConversation, newConversation, send } = useChat()
  const [input, setInput] = useState('')
  const [sidebarOpen, setSidebarOpen] = useState(true)
  const { refresh: refreshDashboard } = useDashboard()
  const bottomRef = useRef(null)
  const prevMsgCount = useRef(0)

  const { speaking, enabled: ttsEnabled, setEnabled: setTtsEnabled, speak, stop: stopSpeech } = useVoiceOutput()
  const { listening, start: startListening, stop: stopListening } = useVoiceInput(text => setInput(text))

  useEffect(() => { init() }, [init])
  useEffect(() => { bottomRef.current?.scrollIntoView({ behavior: 'smooth' }) }, [messages, typing])

  // Auto-speak new assistant messages
  useEffect(() => {
    if (messages.length > prevMsgCount.current) {
      const last = messages[messages.length - 1]
      if (last?.role === 'assistant' && last.id !== 'welcome' && ttsEnabled) {
        speak(last.content)
      }
    }
    prevMsgCount.current = messages.length
  }, [messages, ttsEnabled, speak])

  const handleSend = () => {
    const text = input.trim()
    if (!text) return
    setInput('')
    send(text, refreshDashboard)
  }

  const handleVoiceToggle = () => {
    if (listening) stopListening()
    else startListening()
  }

  const emotion        = session?.emotion
  const burnout        = session?.burnout
  const vector         = session?.emotional_state
  const secondary      = emotion?.secondary_emotions || []
  const topExplanation = session?.explanations?.[0] || null
  // burnout.level may be a string (restored from analysis) or an object with .value (live pipeline)
  const burnoutLevel   = burnout ? (typeof burnout.level === 'string' ? burnout.level : burnout.level?.value) : null

  return (
    <DashboardLayout>
      <div className="flex h-screen overflow-hidden">

        {/* ── Conversations sidebar ── */}
        <div className={`${sidebarOpen ? 'w-64' : 'w-0'} flex-shrink-0 transition-all duration-200 overflow-hidden border-r border-gray-200/50 dark:border-white/5 flex flex-col bg-gray-50 dark:bg-gray-900/50`}>
          <div className="p-3 flex items-center justify-between border-b border-gray-200/50 dark:border-white/5">
            <span className="text-sm font-semibold text-gray-700 dark:text-gray-300">Conversations</span>
            <button onClick={newConversation} className="p-1.5 rounded-lg hover:bg-indigo-500/10 text-indigo-500 transition-all" title="New chat">
              <Plus size={16} />
            </button>
          </div>
          <div className="flex-1 overflow-y-auto p-2 space-y-1">
            {conversations.length === 0 && (
              <p className="text-xs text-gray-400 text-center mt-4">No conversations yet</p>
            )}
            {conversations.map(c => (
              <button
                key={c.id}
                onClick={() => openConversation(c)}
                className={`w-full text-left px-3 py-2.5 rounded-xl transition-all group ${activeConvId === c.id ? 'bg-indigo-500/10 text-indigo-500' : 'hover:bg-gray-100 dark:hover:bg-white/5 text-gray-700 dark:text-gray-300'}`}
              >
                <div className="flex items-center gap-2">
                  <MessageSquare size={13} className="flex-shrink-0 opacity-60" />
                  <span className="text-xs font-medium truncate flex-1">{c.preview}</span>
                </div>
                <div className="flex items-center gap-2 mt-1 ml-5">
                  <span className="text-[10px] text-gray-400">{c.time}</span>
                  {c.emotion && (
                    <span className={`text-[10px] px-1.5 py-0.5 rounded-full ${emotionColors[c.emotion?.toLowerCase()] || emotionColors.neutral}`}>
                      {formatEmotion(c.emotion)}
                    </span>
                  )}
                </div>
                {c.vector && (
                  <div className="flex gap-0.5 mt-1.5 ml-5">
                    {DIMS.map(({ key, neg }) => {
                      const pct = Math.round(getVectorValue(c.vector, key) * 100)
                      return (
                        <div key={key} className="flex-1 bg-gray-200 dark:bg-white/5 rounded-full h-1" title={`${key}: ${getVectorValue(c.vector, key).toFixed(2)}`}>
                          <div className="h-1 rounded-full" style={{ width: `${pct}%`, background: neg ? '#f97316' : '#6366f1' }} />
                        </div>
                      )
                    })}
                  </div>
                )}
              </button>
            ))}
          </div>
        </div>

        {/* ── Chat area ── */}
        <div className="flex-1 flex flex-col min-w-0">
          <div className="p-4 border-b border-gray-200/50 dark:border-white/5 glass-card rounded-none flex items-center gap-3">
            <button onClick={() => setSidebarOpen(v => !v)} className="p-1.5 rounded-lg hover:bg-gray-100 dark:hover:bg-white/5 text-gray-400 transition-all">
              <ChevronLeft size={16} className={`transition-transform ${sidebarOpen ? '' : 'rotate-180'}`} />
            </button>
            <div className="w-9 h-9 rounded-xl gradient-bg flex items-center justify-center">
              <Brain size={16} className="text-white" />
            </div>
            <div>
              <div className="font-semibold text-gray-900 dark:text-white text-sm">KURAL AI</div>
              <div className="text-xs text-green-500 flex items-center gap-1">
                <span className="w-1.5 h-1.5 bg-green-500 rounded-full inline-block animate-pulse" />
                {pipelineMode === 'roberta' ? 'RoBERTa active' : 'Heuristic mode'}
              </div>
            </div>
            <div className="ml-auto">
              <div className="px-3 py-1.5 rounded-lg bg-indigo-500/10 text-indigo-500 text-xs font-medium flex items-center gap-1">
                <Zap size={11} /> Live Emotion Detection
              </div>
            </div>
          </div>

          <div className="flex-1 overflow-y-auto p-5 space-y-4">
            {messages.map(msg => (
              <div key={msg.id} className={`flex gap-3 ${msg.role === 'user' ? 'flex-row-reverse' : ''}`}>
                {msg.role === 'assistant' && (
                  <div className="w-8 h-8 rounded-xl gradient-bg flex items-center justify-center flex-shrink-0 mt-1">
                    <Brain size={13} className="text-white" />
                  </div>
                )}
                <div className={`max-w-[70%] flex flex-col gap-1 ${msg.role === 'user' ? 'items-end' : 'items-start'}`}>
                  <div className={`px-4 py-3 rounded-2xl text-sm leading-relaxed ${msg.role === 'user' ? 'gradient-bg text-white rounded-tr-sm' : 'glass-card text-gray-800 dark:text-gray-200 rounded-tl-sm'}`}>
                    {msg.content}
                  </div>
                  <div className={`flex items-center gap-2 ${msg.role === 'user' ? 'flex-row-reverse' : ''}`}>
                    <span className="text-xs text-gray-400 flex items-center gap-1"><Clock size={10} /> {msg.time}</span>
                    {msg.emotion && (
                      <span className={`px-2 py-0.5 rounded-full text-xs font-medium ${emotionColors[msg.emotion?.toLowerCase()] || emotionColors.neutral}`}>
                        {formatEmotion(msg.emotion)}
                      </span>
                    )}
                  </div>
                  {msg.role === 'assistant' && msg.id !== 'welcome' && (
                    <DriftAnalysisPanel analysis={analyses[msg.id]} />
                  )}
                </div>
              </div>
            ))}

            {typing && (
              <div className="flex gap-3">
                <div className="w-8 h-8 rounded-xl gradient-bg flex items-center justify-center flex-shrink-0">
                  <Brain size={13} className="text-white" />
                </div>
                <div className="glass-card px-4 py-3 rounded-2xl rounded-tl-sm flex items-center gap-1">
                  {[0,1,2].map(i => <span key={i} className="w-2 h-2 bg-indigo-500 rounded-full typing-dot" style={{ animationDelay: `${i * 0.2}s` }} />)}
                </div>
              </div>
            )}
            <div ref={bottomRef} />
          </div>

          {error && <p className="px-5 pb-1 text-sm text-red-400">{error}</p>}

          <div className="p-4 border-t border-gray-200/50 dark:border-white/5">
            <div className="flex items-center gap-3 glass-card p-2 rounded-2xl">
              {/* Voice input button */}
              <button type="button" onClick={handleVoiceToggle}
                className={`p-2 rounded-xl transition-all ${
                  listening
                    ? 'bg-red-500/20 text-red-400 animate-pulse'
                    : 'hover:bg-indigo-50 dark:hover:bg-indigo-500/10 text-gray-400'
                }`}
                title={listening ? 'Stop listening' : 'Speak your message'}
              >
                {listening ? <MicOff size={18} /> : <Mic size={18} />}
              </button>

              <input
                value={input}
                onChange={e => setInput(e.target.value)}
                onKeyDown={e => e.key === 'Enter' && handleSend()}
                placeholder={listening ? 'Listening...' : "Share how you're feeling..."}
                className="flex-1 bg-transparent text-sm text-gray-900 dark:text-white placeholder-gray-400 outline-none"
              />

              {/* TTS toggle */}
              <button type="button"
                onClick={() => { stopSpeech(); setTtsEnabled(v => !v) }}
                className={`p-2 rounded-xl transition-all ${
                  ttsEnabled
                    ? (speaking ? 'text-indigo-400 animate-pulse' : 'text-indigo-400 hover:bg-indigo-500/10')
                    : 'text-gray-500 hover:bg-gray-100 dark:hover:bg-white/5'
                }`}
                title={ttsEnabled ? 'Mute voice output' : 'Enable voice output'}
              >
                {ttsEnabled ? <Volume2 size={18} /> : <VolumeX size={18} />}
              </button>

              <button type="button" onClick={handleSend} disabled={typing}
                className="p-2 rounded-xl gradient-bg text-white hover:opacity-90 transition-all disabled:opacity-50">
                <Send size={16} />
              </button>
            </div>
            {listening && (
              <p className="text-xs text-red-400 mt-1.5 ml-2 flex items-center gap-1">
                <span className="w-1.5 h-1.5 bg-red-400 rounded-full animate-pulse inline-block" />
                Listening — speak now, result will appear above
              </p>
            )}
          </div>
        </div>

        {/* ── Session Analysis panel ── */}
        <div className="hidden lg:flex w-68 flex-col border-l border-gray-200/50 dark:border-white/5 p-4 gap-4 overflow-y-auto" style={{ width: '17rem' }}>
          <h3 className="font-bold text-gray-900 dark:text-white text-sm">Session Analysis</h3>

          <div className="flex items-center justify-between gap-1 text-[10px] text-gray-500" aria-label="Analysis pipeline">
            <span className="text-indigo-400">Text</span>
            <span>→</span>
            <span className="text-indigo-400">RoBERTa</span>
            <span>→</span>
            <span className="text-indigo-400">7D Profile</span>
            <span>→</span>
            <span className="text-orange-400">Burnout</span>
          </div>

          <div className="glass-card p-4 space-y-3">
            <div className="text-xs text-gray-500 font-medium uppercase tracking-wide flex items-center justify-between">
              <span>Current Emotion</span>
              <span className="relative group" title="Classification confidence indicates how confident the emotion classifier is in its predicted emotion. The 7D emotional profile represents the user's emotional state across seven dimensions. These values are not expected to be equal.">
                <Info size={13} aria-label="About classification confidence and 7D profile" />
                <span className="pointer-events-none absolute right-0 top-5 z-20 hidden w-56 rounded-lg bg-gray-900 p-2 text-[10px] normal-case leading-relaxed text-gray-200 shadow-xl group-hover:block">
                  Classification confidence indicates how confident the emotion classifier is in its predicted emotion. The 7D emotional profile represents the user's emotional state across seven dimensions. These values are not expected to be equal.
                </span>
              </span>
            </div>
            <div className="flex items-center gap-2">
              <span className="text-xl">🧠</span>
              <div>
                <div className="font-semibold text-gray-900 dark:text-white text-sm">
                  {emotion ? formatEmotion(emotion.emotion) : '—'}
                </div>
                <div className="text-xs text-gray-500">
                  {emotion ? `${Math.round(emotion.confidence * 100)}% Confidence` : 'Send a message'}
                </div>
                {emotion && <div className="text-[10px] text-gray-500 mt-0.5">RoBERTa Classification Confidence</div>}
              </div>
            </div>
            {emotion && (
              <div className="w-full bg-gray-200 dark:bg-white/5 rounded-full h-1.5">
                <div className="h-1.5 rounded-full bg-indigo-500 transition-all" style={{ width: `${emotion.confidence * 100}%` }} />
              </div>
            )}
          </div>

          <div className="glass-card p-4 space-y-2.5">
            <div className="text-xs text-gray-500 font-medium uppercase tracking-wide flex items-center gap-1">
              <TrendingUp size={10} /> 7D Emotional Profile
            </div>
            <p className="text-[10px] text-gray-500 leading-relaxed">
              A multidimensional emotional-state representation. Values are normalized from 0 to 1.
            </p>
            {vector ? DIMS.map(({ key, neg }) => {
              const val = getVectorValue(vector, key)
              const pct = Math.round(val * 100)
              return (
                <div key={key}>
                  <div className="flex justify-between text-xs mb-0.5">
                    <span className="text-gray-400 truncate w-32" title={key}>{key}</span>
                    <span className={`font-semibold ${neg ? (pct > 60 ? 'text-red-400' : pct > 40 ? 'text-orange-400' : 'text-gray-400') : (pct > 60 ? 'text-green-400' : pct > 40 ? 'text-indigo-400' : 'text-gray-400')}`}>
                      {val.toFixed(2)}
                    </span>
                  </div>
                  <div className="w-full bg-gray-200 dark:bg-white/5 rounded-full h-1.5">
                    <div className="h-1.5 rounded-full transition-all duration-500" style={{
                      width: `${pct}%`,
                      background: neg ? (pct > 60 ? '#ef4444' : pct > 40 ? '#f97316' : '#6b7280') : (pct > 60 ? '#22c55e' : pct > 40 ? '#6366f1' : '#6b7280')
                    }} />
                  </div>
                </div>
              )
            }) : <p className="text-xs text-gray-500">Appears after first message.</p>}
            <p className="text-[10px] text-gray-500 leading-relaxed pt-1 border-t border-white/5">
              These scores represent the normalized values of the seven emotional dimensions and are different from RoBERTa's classification confidence.
            </p>
          </div>

          {secondary.length > 0 && (
            <div className="glass-card p-4 space-y-2">
              <div className="text-xs text-gray-500 font-medium uppercase tracking-wide">Co-Emotions</div>
              {secondary.slice(0, 4).map(e => (
                <div key={e.emotion} className="flex items-center gap-2">
                  <span className="text-xs text-gray-400 w-24 truncate">{formatEmotion(e.emotion)}</span>
                  <div className="flex-1 bg-gray-200 dark:bg-white/5 rounded-full h-1.5">
                    <div className="h-1.5 rounded-full bg-orange-400 transition-all" style={{ width: `${Math.round(e.score * 100)}%` }} />
                  </div>
                  <span className="text-xs text-gray-500 w-7 text-right">{Math.round(e.score * 100)}%</span>
                </div>
              ))}
            </div>
          )}

          {topExplanation && (
            <div className="glass-card p-4 space-y-1 border-l-2 border-indigo-500">
              <div className="text-xs text-indigo-400 font-semibold">{topExplanation.title}</div>
              <p className="text-xs text-gray-400 leading-relaxed">{topExplanation.body}</p>
            </div>
          )}

          <div className="glass-card p-4 space-y-2">
            <div className="text-xs text-gray-500 font-medium uppercase tracking-wide">Session Stats</div>
            {[
              ['Messages', String(messages.filter(m => m.id !== 'welcome').length)],
              ['Burnout Risk', burnoutLevel || '—'],
              ['Burnout Score', burnout ? `${Math.round(burnout.score * 100)}/100` : '—'],
              ['Classifier', emotion?.classifier || pipelineMode],
            ].map(([k, v]) => (
              <div key={k} className="flex justify-between text-xs">
                <span className="text-gray-500">{k}</span>
                <span className="font-medium text-gray-900 dark:text-white">{v}</span>
              </div>
            ))}
          </div>
        </div>

      </div>
    </DashboardLayout>
  )
}
