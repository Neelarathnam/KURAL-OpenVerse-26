import { Brain, Github, Linkedin, Mail } from 'lucide-react'
import { Link } from 'react-router-dom'

export default function Footer() {
  return (
    <footer className="border-t border-gray-200/50 dark:border-white/5 bg-white/50 dark:bg-gray-950/50 backdrop-blur-xl">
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
              Every Voice Tells a Story. KURAL Understands It.
            </p>
          </div>
          <div>
            <h4 className="font-semibold text-sm mb-3 text-gray-900 dark:text-white">Product</h4>
            <div className="flex flex-col gap-2">
              {['Features', 'Dashboard', 'Analytics', 'API'].map(l => (
                <span key={l} className="text-sm text-gray-500 dark:text-gray-400 hover:text-indigo-600 dark:hover:text-indigo-400 cursor-pointer transition-colors">{l}</span>
              ))}
            </div>
          </div>
          <div>
            <h4 className="font-semibold text-sm mb-3 text-gray-900 dark:text-white">Research</h4>
            <div className="flex flex-col gap-2">
              {['Research Paper', 'Dataset', 'AI Models', 'Publications'].map(l => (
                <span key={l} className="text-sm text-gray-500 dark:text-gray-400 hover:text-indigo-600 dark:hover:text-indigo-400 cursor-pointer transition-colors">{l}</span>
              ))}
            </div>
          </div>
          <div>
            <h4 className="font-semibold text-sm mb-3 text-gray-900 dark:text-white">Legal</h4>
            <div className="flex flex-col gap-2">
              {['Privacy Policy', 'Terms of Service', 'Contact'].map(l => (
                <span key={l} className="text-sm text-gray-500 dark:text-gray-400 hover:text-indigo-600 dark:hover:text-indigo-400 cursor-pointer transition-colors">{l}</span>
              ))}
            </div>
          </div>
        </div>
        <div className="flex flex-col md:flex-row items-center justify-between pt-8 border-t border-gray-200/50 dark:border-white/5">
          <p className="text-sm text-gray-500 dark:text-gray-400">© 2025 KURAL. Built for research & innovation.</p>
          <div className="flex items-center gap-4 mt-4 md:mt-0">
            <a href="#" className="p-2 rounded-lg glass hover:bg-indigo-50 dark:hover:bg-indigo-500/10 transition-all">
              <Github size={18} className="text-gray-500 dark:text-gray-400" />
            </a>
            <a href="#" className="p-2 rounded-lg glass hover:bg-indigo-50 dark:hover:bg-indigo-500/10 transition-all">
              <Linkedin size={18} className="text-gray-500 dark:text-gray-400" />
            </a>
            <a href="#" className="p-2 rounded-lg glass hover:bg-indigo-50 dark:hover:bg-indigo-500/10 transition-all">
              <Mail size={18} className="text-gray-500 dark:text-gray-400" />
            </a>
          </div>
        </div>
      </div>
    </footer>
  )
}
