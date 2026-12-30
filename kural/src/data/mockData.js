export const emotionTrendData = [
  { day: 'Mon', stress: 65, anxiety: 55, positive: 70, motivation: 60 },
  { day: 'Tue', stress: 70, anxiety: 60, positive: 65, motivation: 55 },
  { day: 'Wed', stress: 55, anxiety: 45, positive: 75, motivation: 70 },
  { day: 'Thu', stress: 80, anxiety: 70, positive: 50, motivation: 45 },
  { day: 'Fri', stress: 60, anxiety: 50, positive: 80, motivation: 75 },
  { day: 'Sat', stress: 40, anxiety: 35, positive: 85, motivation: 80 },
  { day: 'Sun', stress: 45, anxiety: 40, positive: 82, motivation: 78 },
]

export const radarData = [
  { dimension: 'Stress', value: 65 },
  { dimension: 'Anxiety', value: 55 },
  { dimension: 'Depressive', value: 40 },
  { dimension: 'Positive', value: 75 },
  { dimension: 'Clarity', value: 70 },
  { dimension: 'Social', value: 60 },
  { dimension: 'Motivation', value: 72 },
]

export const emotionDistribution = [
  { name: 'Neutral', value: 30, color: '#6366f1' },
  { name: 'Happy', value: 25, color: '#8b5cf6' },
  { name: 'Stressed', value: 20, color: '#06b6d4' },
  { name: 'Anxious', value: 15, color: '#a78bfa' },
  { name: 'Sad', value: 10, color: '#67e8f9' },
]

export const burnoutTrend = [
  { week: 'W1', risk: 25 },
  { week: 'W2', risk: 35 },
  { week: 'W3', risk: 45 },
  { week: 'W4', risk: 40 },
  { week: 'W5', risk: 55 },
  { week: 'W6', risk: 48 },
  { week: 'W7', risk: 62 },
  { week: 'W8', risk: 58 },
]

export const driftData = [
  { date: 'Jan 1', score: 0.2 },
  { date: 'Jan 8', score: 0.35 },
  { date: 'Jan 15', score: 0.28 },
  { date: 'Jan 22', score: 0.45 },
  { date: 'Jan 29', score: 0.52 },
  { date: 'Feb 5', score: 0.41 },
  { date: 'Feb 12', score: 0.38 },
]

export const conversations = [
  { id: 1, date: 'Today 2:30 PM', summary: 'Discussed exam stress and upcoming deadlines', emotion: 'Stressed', score: 72 },
  { id: 2, date: 'Yesterday 4:15 PM', summary: 'Talked about weekend plans and relaxation', emotion: 'Happy', score: 85 },
  { id: 3, date: 'Jan 28 11:00 AM', summary: 'Expressed concerns about group project', emotion: 'Anxious', score: 61 },
  { id: 4, date: 'Jan 27 3:45 PM', summary: 'Shared positive feedback from professor', emotion: 'Excited', score: 90 },
]

export const adminStudents = [
  { id: 1, name: 'Student A', risk: 'High', burnout: 78, emotion: 'Stressed' },
  { id: 2, name: 'Student B', risk: 'Moderate', burnout: 55, emotion: 'Anxious' },
  { id: 3, name: 'Student C', risk: 'Mild', burnout: 38, emotion: 'Neutral' },
  { id: 4, name: 'Student D', risk: 'Low', burnout: 22, emotion: 'Happy' },
  { id: 5, name: 'Student E', risk: 'High', burnout: 82, emotion: 'Depressed' },
]
