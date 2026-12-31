import { Link } from 'react-router-dom'
import Navbar from '../components/Navbar'
import Footer from '../components/Footer'
import { Brain, Target, Cpu, Rocket, Users, BookOpen, Zap, Shield } from 'lucide-react'

const team = [
  { name: 'Neela Rathnam K U', handle: 'Neelarathnam', role: 'AI/ML Backend & Pipeline Integration', avatar: 'NR', color: 'from-teal-600 to-cyan-600' },
  { name: 'Nashifa N', handle: 'Mohammadnashifa', role: 'Frontend UI & Data Visualization', avatar: 'NN', color: 'from-slate-700 to-teal-700' },
  { name: 'Tharunmithran S K', handle: 'tharunmithran', role: 'Testing, Deployment & Documentation', avatar: 'TS', color: 'from-cyan-700 to-blue-800' },
]

const techStack = [
  { label: 'Emotion Model', value: 'RoBERTa-large (7-class fine-tuned)', color: '#0f766e' },
  { label: '7D Profiling', value: 'Probability → 7D Wellbeing Space', color: '#1e3a5f' },
  { label: 'Drift Analysis', value: 'TEDA (Linear Regression Slopes)', color: '#0284c7' },
  { label: 'Stability & Risk', value: 'ESI + ABRE (Non-clinical)', color: '#0d9488' },
  { label: 'Explainability', value: 'Rule-based XRE Attributions', color: '#d97706' },
  { label: 'Stack', value: 'FastAPI + React (Vite) + Recharts', color: '#334155' },
]

export default function About() {
  return (
    <div className="min-h-screen bg-[var(--kural-bg)] text-[var(--kural-ink)]">
      <Navbar />

      <div className="max-w-5xl mx-auto px-6 pt-32 pb-16 space-y-20">
        {/* Hero */}
        <div className="text-center">
          <div className="w-20 h-20 rounded-2xl gradient-bg flex items-center justify-center mx-auto mb-6">
            <Brain size={40} className="text-white" />
          </div>
          <h1 className="text-5xl font-display font-bold text-[var(--kural-navy)] mb-4">
            About <span className="gradient-text">KURAL</span>
          </h1>
          <p className="text-xl text-[var(--kural-muted)] max-w-2xl mx-auto leading-relaxed">
            An Emotionally Intelligent Academic Wellbeing Companion designed by Team ThinkInnov for OpenVerse &apos;26.
          </p>
        </div>

        {/* Mission */}
        <div className="rounded-2xl border border-[var(--kural-line)] bg-white p-8">
          <div className="flex items-start gap-6">
            <div className="w-14 h-14 rounded-2xl gradient-bg flex items-center justify-center flex-shrink-0">
              <Target size={28} className="text-white" />
            </div>
            <div>
              <h2 className="text-2xl font-display text-[var(--kural-navy)] mb-3">Our Mission</h2>
              <p className="text-[var(--kural-muted)] leading-relaxed text-lg">
                KURAL protects student mental wellbeing before distress becomes a crisis.
                By combining transformer-based emotion recognition, seven-dimensional wellbeing profiling,
                longitudinal drift analysis, and transparent explanations, KURAL offers early, non-clinical
                academic support without claiming medical diagnosis.
              </p>
            </div>
          </div>
        </div>

        {/* Research */}
        <div>
          <div className="flex items-center gap-3 mb-6">
            <div className="w-10 h-10 rounded-xl bg-teal-500/10 flex items-center justify-center">
              <BookOpen size={20} className="text-[var(--kural-teal)]" />
            </div>
            <h2 className="text-2xl font-display text-[var(--kural-navy)]">Research Foundation</h2>
          </div>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {[
              { title: 'RoBERTa-large Emotion Recognition', desc: 'Fine-tuned on emotion classification data across seven classes: joy, neutral, anger, optimism, confusion, sadness, and anxiety.' },
              { title: 'Seven-Dimensional Profiling', desc: 'Projects emotion probabilities onto Stress, Anxiety, Depressive Affect, Positive Affect, Cognitive Clarity, Social Connectedness, and Motivation.' },
              { title: 'TEDA, ESI & ABRE Analytics', desc: 'Tracks temporal emotion drift (TEDA), emotional stability (ESI), and academic burnout risk estimation (ABRE) across sessions.' },
              { title: 'Transparent Explainability', desc: '“Why this insight?” surfaces rule-based pipeline attributions, uncertainty, and non-clinical limits — never falsely claiming SHAP or LIME.' },
            ].map(r => (
              <div key={r.title} className="rounded-2xl border border-[var(--kural-line)] bg-white p-5 hover:border-[var(--kural-teal)] transition-all">
                <h3 className="font-bold text-[var(--kural-navy)] mb-2">{r.title}</h3>
                <p className="text-sm text-[var(--kural-muted)] leading-relaxed">{r.desc}</p>
              </div>
            ))}
          </div>
        </div>

        {/* Technology */}
        <div>
          <div className="flex items-center gap-3 mb-6">
            <div className="w-10 h-10 rounded-xl bg-cyan-500/10 flex items-center justify-center">
              <Cpu size={20} className="text-cyan-700" />
            </div>
            <h2 className="text-2xl font-display text-[var(--kural-navy)]">Technology Stack</h2>
          </div>
          <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 gap-4">
            {techStack.map(t => (
              <div key={t.label} className="rounded-2xl border border-[var(--kural-line)] bg-white p-4 flex items-center gap-3">
                <div className="w-3 h-3 rounded-full flex-shrink-0" style={{ background: t.color }} />
                <div>
                  <div className="text-xs text-[var(--kural-muted)]">{t.label}</div>
                  <div className="text-sm font-semibold text-[var(--kural-navy)]">{t.value}</div>
                </div>
              </div>
            ))}
          </div>
        </div>

        {/* Responsible AI note */}
        <div className="rounded-2xl border border-[var(--kural-line)] bg-white p-6 flex items-start gap-4">
          <Shield size={24} className="text-[var(--kural-teal)] flex-shrink-0 mt-0.5" />
          <div className="text-sm text-[var(--kural-muted)] leading-relaxed">
            <strong className="text-[var(--kural-navy)]">Non-clinical boundary:</strong> KURAL is an academic wellbeing companion, not a clinical diagnostic tool.
            Crisis phrases trigger a dedicated safety pathway with support helplines. See{' '}
            <Link to="/ai-transparency" className="text-[var(--kural-teal)] underline">AI Transparency</Link> for verified metrics and limitations.
          </div>
        </div>

        {/* Future Scope */}
        <div className="rounded-2xl border border-[var(--kural-line)] bg-white p-8">
          <div className="flex items-start gap-6">
            <div className="w-14 h-14 rounded-2xl bg-gradient-to-br from-teal-600 to-slate-800 flex items-center justify-center flex-shrink-0">
              <Rocket size={28} className="text-white" />
            </div>
            <div>
              <h2 className="text-2xl font-display text-[var(--kural-navy)] mb-3">Future Scope</h2>
              <ul className="space-y-2 text-[var(--kural-muted)]">
                {[
                  'Lightweight distilled models for faster, lower-cost public inference',
                  'Multimodal emotion cues (text paired with optional voice prosody)',
                  'Privacy-preserving counselor dashboards with explicit student consent',
                  'Multilingual support for regional academic communities',
                  'Calibrated uncertainty UX and stronger minority-class F1',
                ].map(f => (
                  <li key={f} className="flex items-center gap-2 text-sm">
                    <Zap size={14} className="text-[var(--kural-teal)] flex-shrink-0" />
                    {f}
                  </li>
                ))}
              </ul>
            </div>
          </div>
        </div>

        {/* Team ThinkInnov */}
        <div>
          <div className="flex items-center gap-3 mb-6">
            <div className="w-10 h-10 rounded-xl bg-teal-500/10 flex items-center justify-center">
              <Users size={20} className="text-[var(--kural-teal)]" />
            </div>
            <h2 className="text-2xl font-display text-[var(--kural-navy)]">Team ThinkInnov</h2>
          </div>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-5">
            {team.map(m => (
              <div key={m.name} className="rounded-2xl border border-[var(--kural-line)] bg-white p-6 text-center hover:border-[var(--kural-teal)] transition-all">
                <div className={`w-16 h-16 rounded-2xl bg-gradient-to-br ${m.color} flex items-center justify-center mx-auto mb-3`}>
                  <span className="text-white font-bold text-lg">{m.avatar}</span>
                </div>
                <div className="font-bold text-[var(--kural-navy)]">{m.name}</div>
                <div className="text-xs text-[var(--kural-teal)] mt-1">@{m.handle}</div>
                <div className="text-xs text-[var(--kural-muted)] mt-2">{m.role}</div>
              </div>
            ))}
          </div>
        </div>
      </div>

      <Footer />
    </div>
  )
}
