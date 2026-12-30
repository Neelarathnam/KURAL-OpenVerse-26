-- =============================================================================
-- ONE-TIME FIX: Make existing KURAL Supabase schema work with FastAPI JWT auth
-- =============================================================================
-- Open: https://supabase.com/dashboard/project/gaensvhqmpmtpyizmzyv/sql/new
-- Paste this entire file → Run
-- =============================================================================

-- 1) Broken auth trigger blocks all sign-ups — remove it
DROP TRIGGER IF EXISTS on_auth_user_created ON auth.users;
DROP FUNCTION IF EXISTS handle_new_user();

-- 2) Allow app-managed profile IDs (no longer require auth.users row)
ALTER TABLE public.profiles DROP CONSTRAINT IF EXISTS profiles_id_fkey;

-- 3) Store bcrypt hashes for KURAL login/register
ALTER TABLE public.profiles
  ADD COLUMN IF NOT EXISTS password_hash TEXT;

-- 4) Conversation summary fields used by the API
ALTER TABLE public.conversations
  ADD COLUMN IF NOT EXISTS last_emotion TEXT,
  ADD COLUMN IF NOT EXISTS drift_state TEXT,
  ADD COLUMN IF NOT EXISTS vector JSONB;

-- 5) Persist burnout on emotion history for the dashboard
ALTER TABLE public.emotion_history
  ADD COLUMN IF NOT EXISTS burnout_score REAL DEFAULT 0;

DO $$ BEGIN
  ALTER TABLE public.emotion_history
    ADD COLUMN burnout_level burnout_level DEFAULT 'Low';
EXCEPTION
  WHEN duplicate_column THEN NULL;
END $$;

-- 6) Full interaction history fields (added for drift analysis)
ALTER TABLE public.emotion_history
  ADD COLUMN IF NOT EXISTS interaction_number INTEGER,
  ADD COLUMN IF NOT EXISTS user_message TEXT,
  ADD COLUMN IF NOT EXISTS recommendation TEXT,
  ADD COLUMN IF NOT EXISTS burnout_risk TEXT;

-- 6) Seed demo accounts (stable UUIDs expected by the backend)
INSERT INTO public.profiles (id, name, email, college, department, role)
VALUES
  (
    'a1111111-1111-4111-8111-111111111111',
    'Aisha Rahman',
    'student@kural.ai',
    'CapeStone Institute of Technology',
    'AI & Data Science',
    'student'
  ),
  (
    'b2222222-2222-4222-8222-222222222222',
    'Dr. Meera Patel',
    'admin@kural.ai',
    'CapeStone Institute of Technology',
    'Counseling Center',
    'admin'
  )
ON CONFLICT (email) DO UPDATE SET
  id = EXCLUDED.id,
  name = EXCLUDED.name,
  college = EXCLUDED.college,
  department = EXCLUDED.department,
  role = EXCLUDED.role;

SELECT email, id, role FROM public.profiles ORDER BY email;
