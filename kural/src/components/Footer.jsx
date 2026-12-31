import { Brain, Github } from 'lucide-react'
import { Link } from 'react-router-dom'

export default function Footer() {
  return (
    <footer className="border-t border-gray-200/50 dark:border-white/5 bg-white/70 dark:bg-gray-950/50 backdrop-blur-xl">
      <div className="max-w-6xl mx-auto px-6 py-12">
        <div className="grid grid-cols-1 md:grid-cols-4 gap-8 mb-8">
          <div>
            <div className="flex items-center gap-2 mb-3">
              <div className="w-8 h-8 rounded-lg gradient-bg flex items-center justify-center">
                <Brain size={16} className="text-white" />
              </div>
              <span className="font-bold gradient-text text-lg">KURAL</span>
            </div>
            <p className="text-sm text-gray-500 dark:text-gray-400 leading-relaxed">
              Protecting mental wellbeing before distress becomes a crisis.
            </p>
          </div>
          <div>
            <h4 className="font-semibold text-sm mb-3 text-gray-900 dark:text-white">Platform</h4>
            <div className="flex flex-col gap-2">
              <Link to="/demo" className="text-sm text-gray-500 dark:text-gray-400 hover:text-[var(--kural-teal)] transition-colors">Judge Demo</Link>
              <Link to="/chat" className="text-sm text-gray-500 dark:text-gray-400 hover:text-[var(--kural-teal)] transition-colors">Start Conversation</Link>
              <Link to="/dashboard" className="text-sm text-gray-500 dark:text-gray-400 hover:text-[var(--kural-teal)] transition-colors">Dashboard</Link>
            </div>
          </div>
          <div>
            <h4 className="font-semibold text-sm mb-3 text-gray-900 dark:text-white">Research</h4>
            <div className="flex flex-col gap-2">
              <Link to="/ai-transparency" className="text-sm text-gray-500 dark:text-gray-400 hover:text-[var(--kural-teal)] transition-colors">AI Transparency</Link>
              <Link to="/about" className="text-sm text-gray-500 dark:text-gray-400 hover:text-[var(--kural-teal)] transition-colors">About &amp; Team</Link>
              <a
                href="https://github.com/Neelarathnam/KURAL-OpenVerse-26"
                target="_blank"
                rel="noreferrer"
                className="text-sm text-gray-500 dark:text-gray-400 hover:text-[var(--kural-teal)] transition-colors"
              >
                GitHub Repository
              </a>
            </div>
          </div>
          <div>
            <h4 className="font-semibold text-sm mb-3 text-gray-900 dark:text-white">Responsible AI</h4>
            <p className="text-sm text-gray-500 dark:text-gray-400 leading-relaxed">
              Non-clinical academic wellbeing companion. Not a medical diagnosis tool.
            </p>
          </div>
        </div>
        <div className="flex flex-col md:flex-row items-center justify-between pt-8 border-t border-gray-200/50 dark:border-white/5">
          <p className="text-sm text-gray-500 dark:text-gray-400">© 2026 KURAL · Team ThinkInnov · OpenVerse &apos;26.</p>
          <div className="flex items-center gap-3 mt-4 md:mt-0">
            <a
              href="https://github.com/Neelarathnam/KURAL-OpenVerse-26"
              target="_blank"
              rel="noreferrer"
              aria-label="KURAL GitHub repository"
              className="p-2 rounded-lg glass hover:bg-teal-50 dark:hover:bg-teal-500/10 transition-all"
            >
              <Github size={18} className="text-gray-500 dark:text-gray-400" />
            </a>
          </div>
        </div>
      </div>
    </footer>
  )
}
