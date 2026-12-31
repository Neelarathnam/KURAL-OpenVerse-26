import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import {
  Activity, AlertTriangle, ArrowLeft, Brain, Gauge, Info, RefreshCw, Shield, Sparkles, TrendingUp,
} from 'lucide-react'
import {
  PolarAngleAxis, PolarGrid, PolarRadiusAxis, Radar, RadarChart, ResponsiveContainer,
  Bar, BarChart, CartesianGrid, Cell, Legend, Line, LineChart, Tooltip, XAxis, YAxis,
} from 'recharts'
import Navbar from '../components/Navbar'
import Footer from '../components/Footer'
import { api } from '../api/client'

const DIMS = [
  'Stress', 'Anxiety', 'Depressive Affect', 'Positive Affect',
  'Cognitive Clarity', 'Social Connectedness', 'Motivation',
]

function getVal(state, key) {
  if (!state) return 0
  return Number(state[key] ?? state[key.replace(/ /g, '_')] ?? 0)
}

export default function DemoMode() {
  const [scenarios, setScenarios] = useState([])
  const [activeId, setActiveId] = useState('exam_stress')
  const [result, setResult] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [health, setHealth] = useState(null)

  useEffect(() => {
    api.listDemoScenarios().then(setScenarios).catch((err) => setError(err.message))
    api.health().then(setHealth).catch(() => setHealth(null))
  }, [])

  const runScenario = async (id) => {
    setActiveId(id)
    setLoading(true)
    setError('')
    try {
      const data = await api.runDemo(id)
      setResult(data)
    } catch (err) {
      setError(err.message || 'Demo failed')
      setResult(null)
    } finally {
      setLoading(false)
    }
  }

  const resetDemo = async () => {
    setResult(null)
    setError('')
    setActiveId('exam_stress')
    try {
      await api.resetDemo()
    } catch {
      /* client-side reset is enough */
    }
  }

  const state = result?.emotional_state
  const radarData = DIMS.map((dim) => ({
    dim: dim.replace(' ', '\n'),
    value: Math.round(getVal(state, dim) * 100),
  }))
  const probData = Object.entries(result?.emotion?.probabilities || {})
    .map(([name, value]) => ({
      name,
      value: Math.round(Number(value) * 100),
    }))
    .sort((a, b) => b.value - a.value)
  const journeyData = (result?.drift_timeline || []).map((pt, idx) => ({
    step: pt.day || `T${idx + 1}`,
    Stress: Math.round(getVal(pt, 'Stress') * 100),
    Anxiety: Math.round(getVal(pt, 'Anxiety') * 100),
    'Positive Affect': Math.round(getVal(pt, 'Positive Affect') * 100),
    Motivation: Math.round(getVal(pt, 'Motivation') * 100),
  }))
  const why = result?.why_insight
  const abre = result?.abre
  const teda = result?.teda
  const esi = result?.esi
  const active = scenarios.find((s) => s.id === activeId)

  return (
    <div className="min-h-screen bg-[var(--kural-bg)] text-[var(--kural-ink)]">
      <Navbar />
      <main className="max-w-6xl mx-auto px-6 pt-28 pb-16">
        <div className="flex flex-wrap items-start justify-between gap-4 mb-8">
          <div>
            <Link to="/" className="inline-flex items-center gap-2 text-sm text-[var(--kural-muted)] hover:text-[var(--kural-teal)] mb-3">
              <ArrowLeft size={14} /> Back to landing
            </Link>
            <h1 className="font-display text-4xl text-[var(--kural-navy)]">Judge Demo Mode</h1>
            <p className="mt-2 max-w-2xl text-[var(--kural-muted)]">
              One-click scenarios for OpenVerse &apos;26. Live RoBERTa inference is labeled clearly.
              Multi-session histories are synthetic demonstration data — not real student conversations.
            </p>
          </div>
          <button onClick={resetDemo} className="btn-secondary inline-flex items-center gap-2">
            <RefreshCw size={16} /> Reset demo
          </button>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-4 gap-4 mb-8">
          {scenarios.map((scenario) => (
            <button
              key={scenario.id}
              onClick={() => runScenario(scenario.id)}
              disabled={loading}
              className={`text-left rounded-2xl border p-4 transition ${
                activeId === scenario.id
                  ? 'border-[var(--kural-teal)] bg-[var(--kural-teal-soft)]'
                  : 'border-[var(--kural-line)] bg-white hover:border-[var(--kural-teal)]'
              }`}
            >
              <div className="text-xs font-semibold tracking-wide text-[var(--kural-teal)] mb-2">
                {scenario.label}
              </div>
              <div className="font-semibold text-[var(--kural-navy)]">{scenario.title}</div>
              <p className="text-sm text-[var(--kural-muted)] mt-2 leading-relaxed">{scenario.description}</p>
            </button>
          ))}
        </div>

        <div className="rounded-2xl border border-[var(--kural-line)] bg-white p-4 mb-6 flex flex-wrap gap-4 text-sm">
          <span className="inline-flex items-center gap-2">
            <Shield size={14} className="text-[var(--kural-teal)]" />
            Health: {health?.status || 'checking…'}
          </span>
          <span>Inference: {health?.inference_mode || health?.pipeline_mode || 'unknown'}</span>
          <span>Modules: {(health?.modules || []).join(', ') || 'TEDA, ESI, ABRE'}</span>
        </div>

        {error && (
          <div className="mb-6 rounded-2xl border border-red-200 bg-red-50 p-4 text-red-700 text-sm">
            {error}
          </div>
        )}

        {loading && (
          <div className="rounded-2xl border border-[var(--kural-line)] bg-white p-10 text-center text-[var(--kural-muted)]">
            <div className="font-medium text-[var(--kural-navy)] mb-1">Running live RoBERTa-large inference…</div>
            <div className="text-sm">CPU inference typically takes 10–35s. First request after idle may take slightly longer.</div>
          </div>
        )}

        {!loading && !result && (
          <div className="rounded-2xl border border-dashed border-[var(--kural-line)] bg-white/70 p-10 text-center">
            <Brain className="mx-auto mb-3 text-[var(--kural-teal)]" />
            <p className="text-[var(--kural-muted)]">Select a scenario above to begin the demonstration.</p>
            <button
              onClick={() => runScenario('exam_stress')}
              className="btn-primary mt-5 inline-flex items-center gap-2"
            >
              <Sparkles size={16} /> Run Scenario 1
            </button>
          </div>
        )}

        {!loading && result && (
          <div className="space-y-6">
            <div className="rounded-2xl border border-[var(--kural-line)] bg-white p-6">
              <div className="flex flex-wrap items-center gap-3 mb-4">
                <span className="px-3 py-1 rounded-full text-xs font-semibold bg-[var(--kural-teal-soft)] text-[var(--kural-teal)]">
                  {active?.label || (result.synthetic ? 'SYNTHETIC HISTORY' : 'LIVE INFERENCE')}
                </span>
                {result.synthetic && (
                  <span className="px-3 py-1 rounded-full text-xs font-semibold bg-amber-50 text-amber-700 border border-amber-200">
                    Synthetic historical data clearly labeled
                  </span>
                )}
              </div>
              <p className="text-sm text-[var(--kural-muted)] mb-2">Student message</p>
              <p className="text-lg text-[var(--kural-navy)] leading-relaxed">{result.user_message?.content}</p>
              <p className="text-sm text-[var(--kural-muted)] mt-5 mb-2">KURAL response</p>
              <p className="leading-relaxed text-[var(--kural-ink)]">{result.assistant_message?.content}</p>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
              <div className="rounded-2xl border border-[var(--kural-line)] bg-white p-5">
                <div className="flex items-center gap-2 mb-3 text-[var(--kural-navy)] font-semibold">
                  <Activity size={16} /> Emotion
                </div>
                <div className="text-3xl font-display capitalize">{result.emotion?.emotion}</div>
                <div className="text-sm text-[var(--kural-muted)] mt-1">
                  Confidence {(Number(result.emotion?.confidence || 0) * 100).toFixed(1)}%
                </div>
                <div className="text-xs text-[var(--kural-muted)] mt-2">
                  Classifier: {result.emotion?.classifier || result.pipeline_mode}
                </div>
              </div>
              <div className="rounded-2xl border border-[var(--kural-line)] bg-white p-5">
                <div className="flex items-center gap-2 mb-3 text-[var(--kural-navy)] font-semibold">
                  <Gauge size={16} /> ABRE Burnout Risk
                </div>
                <div className="text-3xl font-display">{abre?.level || result.burnout?.level}</div>
                <div className="text-sm text-[var(--kural-muted)] mt-1">
                  Score {Math.round(Number(abre?.score ?? result.burnout?.score ?? 0) * 100)}%
                </div>
                <p className="text-xs text-[var(--kural-muted)] mt-2 leading-relaxed">
                  Risk estimation only — not a clinical diagnosis.
                </p>
              </div>
              <div className="rounded-2xl border border-[var(--kural-line)] bg-white p-5">
                <div className="flex items-center gap-2 mb-3 text-[var(--kural-navy)] font-semibold">
                  <TrendingUp size={16} /> ESI Stability
                </div>
                <div className="text-2xl font-display">{esi?.level || 'Insufficient data'}</div>
                <p className="text-sm text-[var(--kural-muted)] mt-2 leading-relaxed">
                  {esi?.explanation || esi?.message || 'Needs ≥3 interactions.'}
                </p>
              </div>
            </div>

            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
              <div className="rounded-2xl border border-[var(--kural-line)] bg-white p-5">
                <h2 className="font-semibold text-[var(--kural-navy)] mb-4">Seven-dimensional profile</h2>
                <div className="h-72">
                  <ResponsiveContainer width="100%" height="100%">
                    <RadarChart data={radarData}>
                      <PolarGrid stroke="#c9d2dc" />
                      <PolarAngleAxis dataKey="dim" tick={{ fill: '#5b6b7c', fontSize: 11 }} />
                      <PolarRadiusAxis angle={30} domain={[0, 100]} tick={{ fill: '#8a97a6', fontSize: 10 }} />
                      <Radar dataKey="value" stroke="#0f766e" fill="#0f766e" fillOpacity={0.25} />
                    </RadarChart>
                  </ResponsiveContainer>
                </div>
              </div>
              <div className="rounded-2xl border border-[var(--kural-line)] bg-white p-5">
                <h2 className="font-semibold text-[var(--kural-navy)] mb-4">Emotion probability distribution</h2>
                <div className="h-72">
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart data={probData}>
                      <CartesianGrid strokeDasharray="3 3" stroke="#e5ebf0" />
                      <XAxis dataKey="name" tick={{ fill: '#5b6b7c', fontSize: 11 }} />
                      <YAxis tick={{ fill: '#8a97a6', fontSize: 11 }} />
                      <Tooltip />
                      <Bar dataKey="value" radius={[6, 6, 0, 0]}>
                        {probData.map((_, i) => (
                          <Cell key={i} fill={i === 0 ? '#0f766e' : '#1e3a5f'} />
                        ))}
                      </Bar>
                    </BarChart>
                  </ResponsiveContainer>
                </div>
              </div>
            </div>

            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
              <div className="rounded-2xl border border-[var(--kural-line)] bg-white p-5">
                <div className="flex items-center gap-2 mb-3">
                  <Info size={16} className="text-[var(--kural-teal)]" />
                  <h2 className="font-semibold text-[var(--kural-navy)]">Why this insight?</h2>
                </div>
                <ul className="space-y-2 text-sm text-[var(--kural-ink)]">
                  <li><strong>Emotion:</strong> {why?.detected_emotion} ({Math.round((why?.model_confidence || 0) * 100)}%)</li>
                  <li><strong>History:</strong> {why?.historical_changes}</li>
                  <li><strong>Stability:</strong> {why?.stability}</li>
                  <li><strong>Recommendation reason:</strong> {why?.recommendation_reason}</li>
                  <li><strong>Uncertainty:</strong> {why?.uncertainty}</li>
                  <li className="text-[var(--kural-muted)]">{why?.limitations}</li>
                </ul>
                {(why?.contributing_dimensions || []).length > 0 && (
                  <div className="mt-4 space-y-2">
                    {why.contributing_dimensions.map((dim) => (
                      <div key={dim.dimension} className="flex justify-between text-sm">
                        <span>{dim.dimension}</span>
                        <span className="text-[var(--kural-muted)]">{Math.round(dim.value * 100)}% · {dim.role}</span>
                      </div>
                    ))}
                  </div>
                )}
              </div>

              <div className="rounded-2xl border border-[var(--kural-line)] bg-white p-5">
                <div className="flex items-center gap-2 mb-3">
                  <AlertTriangle size={16} className="text-amber-600" />
                  <h2 className="font-semibold text-[var(--kural-navy)]">TEDA · Emotional journey</h2>
                </div>
                <p className="text-sm leading-relaxed mb-4">{teda?.overall || teda?.message}</p>
                {teda?.trends && (
                  <div className="grid grid-cols-1 sm:grid-cols-2 gap-2 text-sm">
                    {Object.entries(teda.trends).map(([dim, trend]) => (
                      <div key={dim} className="rounded-xl bg-[var(--kural-bg)] px-3 py-2 flex justify-between gap-2">
                        <span>{dim}</span>
                        <span className="text-[var(--kural-muted)]">{trend}</span>
                      </div>
                    ))}
                  </div>
                )}
                {(abre?.factors || []).length > 0 && (
                  <div className="mt-4">
                    <p className="text-sm font-semibold mb-2">ABRE contributing factors</p>
                    <ul className="list-disc pl-5 text-sm text-[var(--kural-muted)] space-y-1">
                      {abre.factors.map((factor) => <li key={factor}>{factor}</li>)}
                    </ul>
                  </div>
                )}
              </div>
            </div>

            {journeyData.length >= 2 && (
              <div className="rounded-2xl border border-[var(--kural-line)] bg-white p-5">
                <div className="flex flex-wrap items-center justify-between gap-2 mb-4">
                  <h2 className="font-semibold text-[var(--kural-navy)]">Emotional journey across sessions</h2>
                  {result.synthetic && (
                    <span className="px-2.5 py-0.5 rounded-full text-xs font-semibold bg-amber-50 text-amber-700 border border-amber-200">
                      Synthetic historical data + live final point
                    </span>
                  )}
                </div>
                <div className="h-72">
                  <ResponsiveContainer width="100%" height="100%">
                    <LineChart data={journeyData}>
                      <CartesianGrid strokeDasharray="3 3" stroke="#e5ebf0" />
                      <XAxis dataKey="step" tick={{ fill: '#5b6b7c', fontSize: 11 }} />
                      <YAxis domain={[0, 100]} tick={{ fill: '#8a97a6', fontSize: 11 }} />
                      <Tooltip />
                      <Legend />
                      <Line type="monotone" dataKey="Stress" stroke="#dc2626" strokeWidth={2.5} dot={{ r: 3 }} />
                      <Line type="monotone" dataKey="Anxiety" stroke="#d97706" strokeWidth={2} dot={{ r: 3 }} />
                      <Line type="monotone" dataKey="Positive Affect" stroke="#0f766e" strokeWidth={2.5} dot={{ r: 3 }} />
                      <Line type="monotone" dataKey="Motivation" stroke="#1e3a5f" strokeWidth={2} dot={{ r: 3 }} />
                    </LineChart>
                  </ResponsiveContainer>
                </div>
              </div>
            )}

            <div className="rounded-2xl border border-[var(--kural-line)] bg-white p-5">
              <h2 className="font-semibold text-[var(--kural-navy)] mb-4">Adaptive academic support</h2>
              <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                {(result.recommendations || []).slice(0, 3).map((rec) => (
                  <div key={rec.id} className="rounded-xl border border-[var(--kural-line)] p-4">
                    <div className="font-semibold text-[var(--kural-navy)]">{rec.title}</div>
                    <p className="text-sm text-[var(--kural-muted)] mt-2 leading-relaxed">{rec.description}</p>
                    <div className="text-xs text-[var(--kural-teal)] mt-3">{rec.duration} · {rec.priority}</div>
                  </div>
                ))}
              </div>
            </div>
          </div>
        )}
      </main>
      <Footer />
    </div>
  )
}
