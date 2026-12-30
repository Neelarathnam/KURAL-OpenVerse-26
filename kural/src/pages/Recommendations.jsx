import DashboardLayout from '../components/DashboardLayout'
import { Wind, Brain, Focus, Target, BookOpen, Moon, Users, Zap, Clock, TrendingUp } from 'lucide-react'
import { useDashboard } from '../hooks/useDashboard'

const iconMap = {
  Wind, Brain, Focus, Target, BookOpen, Moon, Users, Zap, PenLine: BookOpen,
}

const impactColor = { High: 'text-red-400', Medium: 'text-yellow-400', Low: 'text-green-400' }

export default function Recommendations() {
  const { data, loading } = useDashboard()

  if (loading || !data) {
    return <DashboardLayout><div className="p-6 text-gray-400">Loading...</div></DashboardLayout>
  }

  const recommendations = data.recommendations || []

  return (
    <DashboardLayout>
      <div className="p-6 space-y-6">
        <div>
          <h1 className="text-2xl font-bold text-gray-900 dark:text-white">Personalized Recommendations</h1>
          <p className="text-gray-500 dark:text-gray-400 text-sm mt-1">
            Wellness actions ranked for your current emotional profile · Burnout: {data.burnout_level}
          </p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {recommendations.map((rec, i) => {
            const Icon = iconMap[rec.icon] || Brain
            return (
              <div key={rec.id} className="glass-card p-5 hover:scale-[1.01] transition-all">
                <div className="flex items-start gap-4">
                  <div className="w-12 h-12 rounded-xl gradient-bg flex items-center justify-center flex-shrink-0">
                    <Icon size={20} className="text-white" />
                  </div>
                  <div className="flex-1">
                    <div className="flex items-center gap-2 mb-1">
                      <span className="text-xs text-indigo-400 font-medium">#{i + 1}</span>
                      <span className="text-xs text-gray-500">{rec.category}</span>
                    </div>
                    <h3 className="font-bold text-gray-900 dark:text-white">{rec.title}</h3>
                    <p className="text-sm text-gray-500 dark:text-gray-400 mt-1">{rec.description}</p>
                    <div className="flex items-center gap-4 mt-3 text-xs">
                      <span className={`font-medium ${impactColor[rec.priority] || 'text-gray-400'}`}>{rec.priority} Priority</span>
                      <span className="text-gray-500 flex items-center gap-1"><Clock size={12} /> {rec.duration}</span>
                      <span className="text-indigo-400 flex items-center gap-1"><TrendingUp size={12} /> {rec.impact}</span>
                    </div>
                  </div>
                </div>
              </div>
            )
          })}
          {!recommendations.length && (
            <p className="text-gray-500 col-span-2">Start a conversation to receive personalized recommendations.</p>
          )}
        </div>
      </div>
    </DashboardLayout>
  )
}
