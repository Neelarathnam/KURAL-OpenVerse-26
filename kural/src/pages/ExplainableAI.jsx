import DashboardLayout from '../components/DashboardLayout'
import { Brain, TrendingUp, AlertTriangle, Shield, Activity, Gauge, Info } from 'lucide-react'
import { useDashboard } from '../hooks/useDashboard'

const riskStyles = {
  Low: 'text-green-500 bg-green-500/10 border-green-500/20',
  Mild: 'text-yellow-500 bg-yellow-500/10 border-yellow-500/20',
  Moderate: 'text-orange-500 bg-orange-500/10 border-orange-500/20',
  High: 'text-red-500 bg-red-500/10 border-red-500/20',
}

const dimensions = [
  { key: 'Stress', alt: 'Stress', negative: true, color: '#f97316' },
  { key: 'Anxiety', alt: 'Anxiety', negative: true, color: '#eab308' },
  { key: 'Depressive Affect', alt: 'Depressive_Affect', negative: true, color: '#ef4444' },
  { key: 'Positive Affect', alt: 'Positive_Affect', negative: false, color: '#22c55e' },
  { key: 'Cognitive Clarity', alt: 'Cognitive_Clarity', negative: false, color: '#8b5cf6' },
  { key: 'Social Connectedness', alt: 'Social_Connectedness', negative: false, color: '#06b6d4' },
  { key: 'Motivation', alt: 'Motivation', negative: false, color: '#6366f1' },
]

const getValue = (state, dimension) => {
  const raw = state?.[dimension.key] ?? state?.[dimension.alt] ?? 0
  return Math.max(0, Math.min(1, Number(raw) || 0))
}

export default function ExplainableAI() {
  const { data, loading, error } = useDashboard()

  if (loading || !data) {
    return <DashboardLayout><div className="p-6 text-gray-400">Loading explanation…</div></DashboardLayout>
  }

  const explanations = data.explanations || []
  const state = data.emotional_state || {}
  const score = Math.round((data.current_burnout_score || 0) * 100)
  const level = data.burnout_level || 'Low'
  const riskClass = riskStyles[level] || riskStyles.Low

  const rankedDimensions = dimensions
    .map((dimension) => {
      const value = getValue(state, dimension)
      const contribution = dimension.negative ? value : 1 - value
      return { ...dimension, value, contribution }
    })
    .sort((a, b) => b.contribution - a.contribution)

  const emotionConfidence = explanations.find((item) => item.title === 'Confidence explanation')
  const classifierText = emotionConfidence?.body?.match(/RoBERTa classifier confidence is (\d+)/i)
  const ensembleText = emotionConfidence?.body?.match(/Burnout ensemble confidence is (\d+)/i)
  const classifierConfidence = classifierText ? Number(classifierText[1]) : null
  const ensembleConfidence = ensembleText ? Number(ensembleText[1]) : null

  return (
    <DashboardLayout>
      <div className="p-6 space-y-6">
        <div>
          <h1 className="text-2xl font-bold text-gray-900 dark:text-white">Explainable AI</h1>
          <p className="text-gray-500 dark:text-gray-400 text-sm mt-1">
            Understand the factors behind KURAL's latest burnout prediction.
          </p>
        </div>

        {error && (
          <div className="glass-card p-4 border border-red-500/20 text-sm text-red-400">{error}</div>
        )}

        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          <div className="glass-card p-6 lg:col-span-1">
            <div className="flex items-center justify-between mb-5">
              <div className="flex items-center gap-2">
                <Gauge size={18} className="text-indigo-500" />
                <h2 className="font-bold text-gray-900 dark:text-white">Predicted Risk</h2>
              </div>
              <span className={`px-3 py-1 rounded-full border text-xs font-bold ${riskClass}`}>{level}</span>
            </div>

            <div className="relative mx-auto w-44 h-44 rounded-full flex items-center justify-center"
              style={{ background: `conic-gradient(#6366f1 ${score}%, rgba(148,163,184,.12) ${score}% 100%)` }}>
              <div className="w-36 h-36 rounded-full glass flex flex-col items-center justify-center">
                <span className="text-4xl font-black text-gray-900 dark:text-white">{score}%</span>
                <span className="text-xs text-gray-500 mt-1">burnout score</span>
              </div>
            </div>

            <p className="text-xs text-gray-500 text-center mt-4 leading-relaxed">
              A continuous estimate derived from emotion, 7D state, and drift consistency.
            </p>
          </div>

          <div className="glass-card p-6 lg:col-span-2">
            <div className="flex items-center gap-2 mb-5">
              <Activity size={18} className="text-indigo-500" />
              <h2 className="font-bold text-gray-900 dark:text-white">Top Risk Factors</h2>
            </div>

            <div className="space-y-4">
              {rankedDimensions.slice(0, 5).map((dimension) => (
                <div key={dimension.key}>
                  <div className="flex items-center justify-between mb-1.5">
                    <span className="text-sm font-medium text-gray-700 dark:text-gray-300">{dimension.key}</span>
                    <div className="flex items-center gap-2">
                      <span className="text-xs text-gray-500">
                        {dimension.negative ? 'Intensity' : 'Depletion'} {Math.round(dimension.contribution * 100)}%
                      </span>
                      <span className="text-sm font-bold" style={{ color: dimension.color }}>
                        {Math.round(dimension.value * 100)}%
                      </span>
                    </div>
                  </div>
                  <div className="h-2 rounded-full bg-gray-200 dark:bg-white/5 overflow-hidden">
                    <div className="h-full rounded-full transition-all duration-700"
                      style={{ width: `${Math.round(dimension.value * 100)}%`, backgroundColor: dimension.color }} />
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          <div className="glass-card p-6">
            <div className="flex items-center gap-2 mb-5">
              <Shield size={18} className="text-cyan-500" />
              <h2 className="font-bold text-gray-900 dark:text-white">Model Confidence</h2>
            </div>
            <div className="space-y-5">
              {[
                { label: 'RoBERTa emotion classifier', value: classifierConfidence },
                { label: 'Burnout ensemble', value: ensembleConfidence },
              ].map((item) => (
                <div key={item.label}>
                  <div className="flex justify-between text-sm mb-2">
                    <span className="text-gray-500">{item.label}</span>
                    <span className="font-bold text-indigo-500">{item.value == null ? '—' : `${item.value}%`}</span>
                  </div>
                  <div className="h-2 rounded-full bg-gray-200 dark:bg-white/5">
                    <div className="h-full rounded-full bg-gradient-to-r from-indigo-500 to-cyan-400"
                      style={{ width: `${item.value || 0}%` }} />
                  </div>
                </div>
              ))}
            </div>
          </div>

          <div className="glass-card p-6">
            <div className="flex items-center gap-2 mb-4">
              <Info size={18} className="text-yellow-500" />
              <h2 className="font-bold text-gray-900 dark:text-white">How to Interpret This</h2>
            </div>
            <p className="text-sm text-gray-500 dark:text-gray-400 leading-relaxed">
              Higher negative-dimension intensity or lower positive-dimension intensity can increase risk.
              KURAL provides decision support, not a medical diagnosis. Persistent or severe concerns should
              be discussed with a qualified professional.
            </p>
          </div>
        </div>

        <div>
          <h2 className="font-bold text-gray-900 dark:text-white mb-4">Prediction Reasoning</h2>
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
            {explanations.map((item, index) => {
              const icons = [Brain, TrendingUp, AlertTriangle, Shield]
              const Icon = icons[index % icons.length]
              return (
                <div key={`${item.title}-${index}`} className="glass-card p-5 hover:border-indigo-500/30 transition-colors">
                  <div className="flex items-start gap-3">
                    <div className="w-9 h-9 shrink-0 rounded-lg bg-indigo-500/10 flex items-center justify-center">
                      <Icon size={17} className="text-indigo-500" />
                    </div>
                    <div>
                      <h3 className="font-bold text-sm text-gray-900 dark:text-white mb-2">{item.title}</h3>
                      <p className="text-sm text-gray-500 dark:text-gray-400 leading-relaxed">{item.body}</p>
                    </div>
                  </div>
                </div>
              )
            })}
            {!explanations.length && (
              <div className="glass-card p-6 col-span-full text-sm text-gray-500">
                Start a conversation to generate prediction explanations.
              </div>
            )}
          </div>
        </div>

        <div className="glass-card p-5">
          <h2 className="font-bold text-gray-900 dark:text-white mb-3">Explainability Method</h2>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4 text-sm">
            <div className="rounded-xl bg-indigo-500/5 p-4">
              <div className="font-bold text-indigo-500 mb-1">1 · Emotion</div>
              <p className="text-gray-500">RoBERTa estimates the dominant emotion and probability distribution.</p>
            </div>
            <div className="rounded-xl bg-cyan-500/5 p-4">
              <div className="font-bold text-cyan-500 mb-1">2 · 7D State</div>
              <p className="text-gray-500">Probabilities are mapped to stress, anxiety, affect, clarity, social, and motivation.</p>
            </div>
            <div className="rounded-xl bg-violet-500/5 p-4">
              <div className="font-bold text-violet-500 mb-1">3 · Risk + Drift</div>
              <p className="text-gray-500">Severity and trend consistency are combined into a burnout estimate.</p>
            </div>
          </div>
        </div>
      </div>
    </DashboardLayout>
  )
}
