import Navbar from '../components/Navbar'
import Footer from '../components/Footer'
import { Brain, Target, Cpu, Database, Rocket, Users, BookOpen, Zap } from 'lucide-react'

const team = [
  { name: 'Alex Johnson', role: 'Lead AI Researcher', avatar: 'AJ', color: 'from-indigo-500 to-violet-500' },
  { name: 'Priya Sharma', role: 'NLP Engineer', avatar: 'PS', color: 'from-violet-500 to-purple-500' },
  { name: 'Marcus Chen', role: 'Full Stack Developer', avatar: 'MC', color: 'from-cyan-500 to-blue-500' },
  { name: 'Sara Williams', role: 'UX Designer', avatar: 'SW', color: 'from-pink-500 to-rose-500' },
]

const techStack = [
  { label: 'Emotion Model', value: 'kural_roberta_7d (Fine-tuned)', color: '#6366f1' },
  { label: 'Burnout Prediction', value: '7D Vector + Drift Ensemble', color: '#8b5cf6' },
  { label: 'Explainability', value: 'XAI Slope + Confidence', color: '#06b6d4' },
  { label: 'Drift Detection', value: 'Linear Regression Slopes', color: '#22c55e' },
  { label: 'Backend', value: 'FastAPI + Python 3.13', color: '#f97316' },
  { label: 'Frontend', value: 'React + Tailwind CSS', color: '#3b82f6' },
]

export default function About() {
  return (
    <div className="min-h-screen bg-white dark:bg-gray-950">
      <Navbar />

      <div className="max-w-5xl mx-auto px-6 pt-32 pb-16 space-y-20">
        {/* Hero */}
        <div className="text-center">
          <div className="w-20 h-20 rounded-2xl gradient-bg flex items-center justify-center mx-auto mb-6">
            <Brain size={40} className="text-white" />
          </div>
          <h1 className="text-5xl font-black text-gray-900 dark:text-white mb-4">
            About <span className="gradient-text">KURAL</span>
          </h1>
          <p className="text-xl text-gray-500 dark:text-gray-400 max-w-2xl mx-auto leading-relaxed">
            An Explainable AI platform designed to understand student emotions, predict burnout, and empower wellness through intelligent conversation.
          </p>
        </div>

        {/* Mission */}
        <div className="glass-card p-8 relative overflow-hidden">
          <div className="absolute inset-0 bg-gradient-to-br from-indigo-500/5 to-violet-500/5" />
          <div className="relative flex items-start gap-6">
            <div className="w-14 h-14 rounded-2xl gradient-bg flex items-center justify-center flex-shrink-0">
              <Target size={28} className="text-white" />
            </div>
            <div>
              <h2 className="text-2xl font-black text-gray-900 dark:text-white mb-3">Our Mission</h2>
              <p className="text-gray-600 dark:text-gray-400 leading-relaxed text-lg">
                KURAL aims to bridge the gap between mental health awareness and technology in academic environments. 
                By leveraging state-of-the-art NLP and explainable AI, we provide students with actionable insights 
                into their emotional wellbeing, helping institutions proactively address burnout before it becomes critical.
              </p>
            </div>
          </div>
        </div>

        {/* Research */}
        <div>
          <div className="flex items-center gap-3 mb-6">
            <div className="w-10 h-10 rounded-xl bg-violet-500/10 flex items-center justify-center">
              <BookOpen size={20} className="text-violet-500" />
            </div>
            <h2 className="text-2xl font-black text-gray-900 dark:text-white">Research Foundation</h2>
          </div>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {[
              { title: 'GoEmotions Dataset', desc: 'Fine-tuned on Google\'s GoEmotions dataset with 58,000+ Reddit comments labeled across 27 emotion categories.' },
              { title: 'Temporal Drift Analysis', desc: 'Novel approach using cosine distance between weekly emotional embedding vectors to quantify emotional drift.' },
              { title: 'Burnout Prediction Model', desc: 'Ensemble model combining Random Forest and LSTM trained on longitudinal student conversation data.' },
              { title: 'SHAP Explainability', desc: 'Every prediction is explained using SHAP values, ensuring transparency and trust in AI decisions.' },
            ].map(r => (
              <div key={r.title} className="glass-card p-5 hover:scale-[1.02] transition-all">
                <h3 className="font-bold text-gray-900 dark:text-white mb-2">{r.title}</h3>
                <p className="text-sm text-gray-500 dark:text-gray-400 leading-relaxed">{r.desc}</p>
              </div>
            ))}
          </div>
        </div>

        {/* Technology */}
        <div>
          <div className="flex items-center gap-3 mb-6">
            <div className="w-10 h-10 rounded-xl bg-cyan-500/10 flex items-center justify-center">
              <Cpu size={20} className="text-cyan-500" />
            </div>
            <h2 className="text-2xl font-black text-gray-900 dark:text-white">Technology Stack</h2>
          </div>
          <div className="grid grid-cols-2 md:grid-cols-3 gap-4">
            {techStack.map(t => (
              <div key={t.label} className="glass-card p-4 flex items-center gap-3">
                <div className="w-3 h-3 rounded-full flex-shrink-0" style={{ background: t.color }} />
                <div>
                  <div className="text-xs text-gray-500 dark:text-gray-400">{t.label}</div>
                  <div className="text-sm font-semibold text-gray-900 dark:text-white">{t.value}</div>
                </div>
              </div>
            ))}
          </div>
        </div>

        {/* Future Scope */}
        <div className="glass-card p-8 relative overflow-hidden">
          <div className="absolute inset-0 bg-gradient-to-br from-cyan-500/5 to-indigo-500/5" />
          <div className="relative flex items-start gap-6">
            <div className="w-14 h-14 rounded-2xl bg-gradient-to-br from-cyan-500 to-blue-500 flex items-center justify-center flex-shrink-0">
              <Rocket size={28} className="text-white" />
            </div>
            <div>
              <h2 className="text-2xl font-black text-gray-900 dark:text-white mb-3">Future Scope</h2>
              <ul className="space-y-2 text-gray-600 dark:text-gray-400">
                {[
                  'Voice emotion analysis using speech prosody features',
                  'Multimodal emotion detection (text + voice + facial)',
                  'Integration with Learning Management Systems (LMS)',
                  'Real-time counselor alert system for high-risk students',
                  'Federated learning for privacy-preserving model training',
                  'Mobile application with offline emotion tracking',
                ].map(f => (
                  <li key={f} className="flex items-center gap-2 text-sm">
                    <Zap size={14} className="text-cyan-500 flex-shrink-0" />
                    {f}
                  </li>
                ))}
              </ul>
            </div>
          </div>
        </div>

        {/* Team */}
        <div>
          <div className="flex items-center gap-3 mb-6">
            <div className="w-10 h-10 rounded-xl bg-pink-500/10 flex items-center justify-center">
              <Users size={20} className="text-pink-500" />
            </div>
            <h2 className="text-2xl font-black text-gray-900 dark:text-white">Our Team</h2>
          </div>
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
            {team.map(m => (
              <div key={m.name} className="glass-card p-6 text-center hover:scale-105 transition-all">
                <div className={`w-16 h-16 rounded-2xl bg-gradient-to-br ${m.color} flex items-center justify-center mx-auto mb-3`}>
                  <span className="text-white font-bold text-lg">{m.avatar}</span>
                </div>
                <div className="font-bold text-gray-900 dark:text-white text-sm">{m.name}</div>
                <div className="text-xs text-gray-500 dark:text-gray-400 mt-1">{m.role}</div>
              </div>
            ))}
          </div>
        </div>
      </div>

      <Footer />
    </div>
  )
}
