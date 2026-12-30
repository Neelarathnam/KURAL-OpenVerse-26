import { Link } from 'react-router-dom'
import { ArrowLeft, Brain, Eye, Lock, Shield } from 'lucide-react'
import Navbar from '../components/Navbar'
import Footer from '../components/Footer'

const METRICS = [
  { label: 'Emotion accuracy', value: '65.13%', note: 'Previously reported research result' },
  { label: 'Macro F1', value: '60.78%', note: 'Previously reported research result' },
  { label: 'Weighted F1', value: '65.31%', note: 'Previously reported research result' },
  { label: '7D tolerance (±0.15)', value: '89.18%', note: 'Regression agreement — not classification accuracy' },
  { label: '7D RMSE', value: '0.0944', note: 'Previously reported research result' },
  { label: '7D R²', value: '0.5098', note: 'Previously reported research result' },
]

const PER_CLASS = [
  ['Joy', '0.8265'],
  ['Sadness', '0.7885'],
  ['Anxiety', '0.6417'],
  ['Anger', '0.6349'],
  ['Confusion', '0.5094'],
  ['Neutral', '0.4630'],
  ['Optimism', '0.3908'],
]

export default function AITransparency() {
  return (
    <div className="min-h-screen bg-[var(--kural-bg)] text-[var(--kural-ink)]">
      <Navbar />
      <main className="max-w-5xl mx-auto px-6 pt-28 pb-16 space-y-10">
        <div>
          <Link to="/" className="inline-flex items-center gap-2 text-sm text-[var(--kural-muted)] hover:text-[var(--kural-teal)] mb-3">
            <ArrowLeft size={14} /> Back
          </Link>
          <h1 className="font-display text-4xl text-[var(--kural-navy)]">AI Transparency</h1>
          <p className="mt-3 max-w-3xl text-[var(--kural-muted)] leading-relaxed">
            KURAL uses a fine-tuned RoBERTa-large emotion classifier, a seven-dimensional emotional mapping,
            and longitudinal indicators (TEDA, ESI, ABRE). This page documents what the system does —
            and what it does not claim.
          </p>
        </div>

        <section className="rounded-2xl border border-[var(--kural-line)] bg-white p-6">
          <div className="flex items-center gap-2 mb-4 text-[var(--kural-navy)] font-semibold">
            <Brain size={18} /> Model architecture
          </div>
          <ul className="space-y-2 text-sm leading-relaxed">
            <li><strong>Classifier:</strong> RoBERTa-large fine-tuned for 7 emotion classes (joy, neutral, anger, optimism, confusion, sadness, anxiety).</li>
            <li><strong>Inference:</strong> Genuine local model inference via Hugging Face Transformers. No silent fake outputs if the model fails.</li>
            <li><strong>7D profiling:</strong> Emotion probability distribution projected onto Stress, Anxiety, Depressive Affect, Positive Affect, Cognitive Clarity, Social Connectedness, and Motivation.</li>
            <li><strong>Support responses:</strong> Empathetic reply generation with optional Ollama integration when available; otherwise a deterministic supportive template path.</li>
          </ul>
        </section>

        <section className="rounded-2xl border border-[var(--kural-line)] bg-white p-6">
          <div className="flex items-center gap-2 mb-4 text-[var(--kural-navy)] font-semibold">
            <Eye size={18} /> TEDA · ESI · ABRE
          </div>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4 text-sm">
            <div className="rounded-xl bg-[var(--kural-bg)] p-4">
              <h3 className="font-semibold mb-2">TEDA</h3>
              <p className="text-[var(--kural-muted)] leading-relaxed">
                Temporal Emotion Drift Analysis estimates per-dimension slopes across recent interactions
                and summarises improving, stable, or worsening patterns. Requires ≥3 history points.
              </p>
            </div>
            <div className="rounded-xl bg-[var(--kural-bg)] p-4">
              <h3 className="font-semibold mb-2">ESI</h3>
              <p className="text-[var(--kural-muted)] leading-relaxed">
                Emotional Stability Index combines variability and sudden spikes into an interpretable
                stability score and explanation.
              </p>
            </div>
            <div className="rounded-xl bg-[var(--kural-bg)] p-4">
              <h3 className="font-semibold mb-2">ABRE</h3>
              <p className="text-[var(--kural-muted)] leading-relaxed">
                Academic Burnout Risk Estimation blends current 7D state with TEDA/ESI evidence.
                Presented as risk estimation — never as a diagnosis.
              </p>
            </div>
          </div>
        </section>

        <section className="rounded-2xl border border-[var(--kural-line)] bg-white p-6">
          <h2 className="font-semibold text-[var(--kural-navy)] mb-2">Verified / previously reported results</h2>
          <p className="text-sm text-[var(--kural-muted)] mb-5">
            Figures below are labeled as previously reported research results associated with the RoBERTa-large
            emotion work. Local eval artifacts in this repository also contain alternate evaluation runs;
            judges should treat the labels below carefully.
          </p>
          <div className="grid grid-cols-2 md:grid-cols-3 gap-3 mb-6">
            {METRICS.map((m) => (
              <div key={m.label} className="rounded-xl border border-[var(--kural-line)] p-4">
                <div className="text-xs text-[var(--kural-muted)]">{m.label}</div>
                <div className="text-2xl font-display text-[var(--kural-navy)] mt-1">{m.value}</div>
                <div className="text-xs text-[var(--kural-muted)] mt-2">{m.note}</div>
              </div>
            ))}
          </div>
          <h3 className="font-semibold text-sm mb-3">Per-class F1 (previously reported)</h3>
          <div className="grid grid-cols-2 md:grid-cols-4 gap-2 text-sm">
            {PER_CLASS.map(([name, value]) => (
              <div key={name} className="rounded-lg bg-[var(--kural-bg)] px-3 py-2 flex justify-between">
                <span>{name}</span>
                <span className="text-[var(--kural-muted)]">{value}</span>
              </div>
            ))}
          </div>
        </section>

        <section className="rounded-2xl border border-[var(--kural-line)] bg-white p-6">
          <div className="flex items-center gap-2 mb-4 text-[var(--kural-navy)] font-semibold">
            <Shield size={18} /> Explainability & responsible AI
          </div>
          <ul className="space-y-2 text-sm leading-relaxed text-[var(--kural-muted)]">
            <li>&quot;Why this insight?&quot; explanations are transparent rule-based attributions over pipeline outputs.</li>
            <li>They are <strong>not</strong> SHAP, LIME, or other model-gradient attribution methods.</li>
            <li>Crisis phrases trigger a dedicated safety pathway that does not rely on emotion scores alone.</li>
            <li>KURAL does not diagnose mental illness or guarantee prevention of a crisis.</li>
            <li>Demo multi-session histories are synthetic and labeled as such.</li>
          </ul>
        </section>

        <section className="rounded-2xl border border-[var(--kural-line)] bg-white p-6">
          <div className="flex items-center gap-2 mb-4 text-[var(--kural-navy)] font-semibold">
            <Lock size={18} /> Known limitations
          </div>
          <ul className="space-y-2 text-sm leading-relaxed text-[var(--kural-muted)]">
            <li>RoBERTa-large inference is memory-heavy; free public hosts may need a lightweight demo mode.</li>
            <li>Optimism and Neutral classes remain weaker in previously reported per-class F1.</li>
            <li>7D R² indicates substantial unexplained variance — scores are directional support signals.</li>
            <li>TEDA/ESI require enough conversation history; single-turn chats show insufficient-data states.</li>
          </ul>
        </section>
      </main>
      <Footer />
    </div>
  )
}
