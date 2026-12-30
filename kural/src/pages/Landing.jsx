import { Link } from 'react-router-dom'
import {
  Activity, ArrowRight, Brain, Eye, HeartHandshake, Lock, MessageSquare, Shield, Sparkles, TrendingUp,
} from 'lucide-react'
import Navbar from '../components/Navbar'
import Footer from '../components/Footer'

const innovations = [
  {
    icon: Brain,
    title: 'Seven-class emotion recognition',
    desc: 'Fine-tuned RoBERTa-large classifies joy, neutral, anger, optimism, confusion, sadness, and anxiety with confidence and full probability distribution.',
  },
  {
    icon: Activity,
    title: 'Seven-dimensional emotional intelligence',
    desc: 'Conversations map onto Stress, Anxiety, Depressive Affect, Positive Affect, Cognitive Clarity, Social Connectedness, and Motivation.',
  },
  {
    icon: TrendingUp,
    title: 'TEDA · ESI · ABRE',
    desc: 'Temporal drift, emotional stability, and academic burnout risk estimation reveal patterns that single-message sentiment tools miss.',
  },
  {
    icon: Eye,
    title: 'Explainable insights',
    desc: '“Why this insight?” shows contributing dimensions, history, recommendation rationale, uncertainty, and non-clinical limits — without fake SHAP claims.',
  },
]

const steps = [
  'Student shares an academic experience in natural language.',
  'Safety screening runs before emotion inference.',
  'RoBERTa predicts emotion and confidence.',
  'Seven-dimensional profiling and longitudinal indicators update.',
  'Explainable, personalized academic support is returned.',
]

export default function Landing() {
  return (
    <div className="min-h-screen bg-[var(--kural-bg)] text-[var(--kural-ink)] overflow-x-hidden">
      <Navbar />

      <section className="relative min-h-[92vh] flex items-center pt-28 pb-16">
        <div className="absolute inset-0 pointer-events-none">
          <div className="absolute inset-0 bg-[radial-gradient(circle_at_18%_20%,rgba(15,118,110,0.14),transparent_42%),radial-gradient(circle_at_85%_15%,rgba(30,58,95,0.16),transparent_36%),linear-gradient(180deg,#e8eef0_0%,#eef2f1_55%,#f5f7f7_100%)]" />
          <div className="absolute inset-0 opacity-[0.35] bg-[url('data:image/svg+xml,%3Csvg xmlns=%22http://www.w3.org/2000/svg%22 width=%2240%22 height=%2240%22 viewBox=%220 0 40 40%22%3E%3Cg fill=%22none%22 stroke=%22%231e3a5f%22 stroke-opacity=%220.05%22%3E%3Cpath d=%22M0 20h40M20 0v40%22/%3E%3C/g%3E%3C/svg%3E')]" />
        </div>

        <div className="relative z-10 max-w-6xl mx-auto px-6 w-full">
          <p className="font-display text-5xl sm:text-6xl lg:text-7xl text-[var(--kural-navy)] tracking-tight animate-[fadeUp_0.7s_ease]">
            KURAL
          </p>
          <p className="mt-4 max-w-2xl text-xl sm:text-2xl text-[var(--kural-ink)] leading-snug animate-[fadeUp_0.9s_ease]">
            Protecting mental wellbeing before distress becomes a crisis.
          </p>
          <p className="mt-4 max-w-xl text-[var(--kural-muted)] leading-relaxed animate-[fadeUp_1.1s_ease]">
            Emotionally intelligent academic wellbeing companion for students —
            multidimensional emotion profiling, longitudinal analysis, and explainable support.
            Academic success should never come at the cost of mental wellbeing.
          </p>
          <div className="mt-8 flex flex-wrap gap-3 animate-[fadeUp_1.25s_ease]">
            <Link to="/chat" className="btn-primary inline-flex items-center gap-2">
              Start Conversation <ArrowRight size={18} />
            </Link>
            <Link to="/demo" className="btn-secondary inline-flex items-center gap-2">
              Explore Demo <Sparkles size={18} />
            </Link>
          </div>
          <p className="mt-6 text-xs text-[var(--kural-muted)]">
            Team ThinkInnov · OpenVerse &apos;26 Final Round · Non-clinical academic support
          </p>
        </div>
      </section>

      <section className="max-w-6xl mx-auto px-6 py-16 grid grid-cols-1 lg:grid-cols-2 gap-10">
        <div>
          <h2 className="font-display text-3xl text-[var(--kural-navy)]">The problem</h2>
          <p className="mt-4 text-[var(--kural-muted)] leading-relaxed">
            Students face examination pressure, emotional exhaustion, anxiety, confusion, reduced motivation,
            and isolation. Generic chatbots, static questionnaires, and single-label sentiment tools often miss
            multidimensional emotional change across conversations.
          </p>
        </div>
        <div>
          <h2 className="font-display text-3xl text-[var(--kural-navy)]">The KURAL approach</h2>
          <p className="mt-4 text-[var(--kural-muted)] leading-relaxed">
            KURAL transforms natural-language conversations into interpretable emotional indicators,
            analyses patterns over time, and provides personalized, explainable, non-clinical academic wellbeing support.
          </p>
        </div>
      </section>

      <section className="bg-white border-y border-[var(--kural-line)]">
        <div className="max-w-6xl mx-auto px-6 py-16">
          <h2 className="font-display text-3xl text-[var(--kural-navy)] mb-8">Core innovation</h2>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
            {innovations.map(({ icon: Icon, title, desc }) => (
              <div key={title} className="rounded-2xl border border-[var(--kural-line)] p-5 hover:border-[var(--kural-teal)] transition">
                <Icon className="text-[var(--kural-teal)] mb-3" size={22} />
                <h3 className="font-semibold text-[var(--kural-navy)]">{title}</h3>
                <p className="mt-2 text-sm text-[var(--kural-muted)] leading-relaxed">{desc}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      <section className="max-w-6xl mx-auto px-6 py-16">
        <h2 className="font-display text-3xl text-[var(--kural-navy)] mb-6">How KURAL works</h2>
        <ol className="space-y-3">
          {steps.map((step, i) => (
            <li key={step} className="flex gap-4 items-start">
              <span className="mt-0.5 w-7 h-7 rounded-full bg-[var(--kural-navy)] text-white text-sm flex items-center justify-center shrink-0">
                {i + 1}
              </span>
              <span className="text-[var(--kural-ink)] leading-relaxed">{step}</span>
            </li>
          ))}
        </ol>
      </section>

      <section className="bg-[var(--kural-navy)] text-white">
        <div className="max-w-6xl mx-auto px-6 py-16 grid grid-cols-1 md:grid-cols-3 gap-8">
          <div>
            <HeartHandshake className="mb-3 text-[var(--kural-teal-bright)]" />
            <h3 className="font-semibold text-lg">Social impact</h3>
            <p className="mt-2 text-sm text-white/75 leading-relaxed">
              Supports early awareness of academic stress and emotional exhaustion before distress escalates.
            </p>
          </div>
          <div>
            <Shield className="mb-3 text-[var(--kural-teal-bright)]" />
            <h3 className="font-semibold text-lg">Responsible AI</h3>
            <p className="mt-2 text-sm text-white/75 leading-relaxed">
              Privacy-conscious storage options, consent, uncertainty communication, crisis resources, and clear non-clinical limits.
            </p>
          </div>
          <div>
            <Lock className="mb-3 text-[var(--kural-teal-bright)]" />
            <h3 className="font-semibold text-lg">Transparency</h3>
            <p className="mt-2 text-sm text-white/75 leading-relaxed">
              Model methodology, previously reported metrics, and known limitations are documented for judges and users.
            </p>
          </div>
        </div>
      </section>

      <section className="max-w-6xl mx-auto px-6 py-16 flex flex-wrap items-center justify-between gap-6">
        <div>
          <h2 className="font-display text-3xl text-[var(--kural-navy)]">Ready for the OpenVerse demo</h2>
          <p className="mt-3 text-[var(--kural-muted)] max-w-xl">
            Explore the judge-friendly demo without account setup, or open a conversation with the full companion.
          </p>
        </div>
        <div className="flex flex-wrap gap-3">
          <Link to="/demo" className="btn-primary inline-flex items-center gap-2">
            <MessageSquare size={18} /> Explore Demo
          </Link>
          <Link to="/ai-transparency" className="btn-secondary inline-flex items-center gap-2">
            AI Transparency
          </Link>
        </div>
      </section>

      <Footer />
    </div>
  )
}
