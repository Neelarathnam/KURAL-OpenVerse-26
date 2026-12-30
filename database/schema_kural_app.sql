-- =============================================================================
-- KURAL App Schema for FastAPI + Supabase (service-role backend)
-- =============================================================================
-- Run this in the Supabase SQL Editor (Dashboard → SQL → New query).
-- Designed for KURAL's JWT auth (not Supabase Auth). Service role bypasses RLS.
-- Safe to re-run (IF NOT EXISTS / DROP POLICY IF EXISTS).
-- =============================================================================

CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pgcrypto";

DO $$ BEGIN
  CREATE TYPE user_role AS ENUM ('student', 'admin');
EXCEPTION WHEN duplicate_object THEN NULL; END $$;

DO $$ BEGIN
  CREATE TYPE burnout_level AS ENUM ('Low', 'Medium', 'High');
EXCEPTION WHEN duplicate_object THEN NULL; END $$;

-- Existing databases may have the legacy Mild/Moderate labels; KURAL writes Medium.
ALTER TYPE burnout_level ADD VALUE IF NOT EXISTS 'Medium';

DO $$ BEGIN
  CREATE TYPE message_role AS ENUM ('user', 'assistant');
EXCEPTION WHEN duplicate_object THEN NULL; END $$;

DO $$ BEGIN
  CREATE TYPE recommendation_priority AS ENUM ('High', 'Medium', 'Low');
EXCEPTION WHEN duplicate_object THEN NULL; END $$;

-- ── Profiles (app-managed; no auth.users dependency) ─────────────────────────

CREATE TABLE IF NOT EXISTS profiles (
    id            UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name          TEXT NOT NULL,
    email         TEXT NOT NULL UNIQUE,
    password_hash TEXT,
    college       TEXT,
    department    TEXT,
    role          user_role NOT NULL DEFAULT 'student',
    created_at    TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at    TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- If an older schema linked profiles to auth.users, detach it
DO $$ BEGIN
  ALTER TABLE profiles DROP CONSTRAINT IF EXISTS profiles_id_fkey;
EXCEPTION WHEN undefined_table THEN NULL;
END $$;

ALTER TABLE profiles ADD COLUMN IF NOT EXISTS password_hash TEXT;

CREATE INDEX IF NOT EXISTS idx_profiles_email ON profiles(email);
CREATE INDEX IF NOT EXISTS idx_profiles_role ON profiles(role);

-- ── Conversations ────────────────────────────────────────────────────────────

CREATE TABLE IF NOT EXISTS conversations (
    id            UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id       UUID NOT NULL REFERENCES profiles(id) ON DELETE CASCADE,
    title         TEXT,
    drift_state   TEXT,
    last_emotion  TEXT,
    vector        JSONB,
    created_at    TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at    TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

ALTER TABLE conversations ADD COLUMN IF NOT EXISTS last_emotion TEXT;
ALTER TABLE conversations ADD COLUMN IF NOT EXISTS drift_state TEXT;
ALTER TABLE conversations ADD COLUMN IF NOT EXISTS vector JSONB;

CREATE INDEX IF NOT EXISTS idx_conversations_user ON conversations(user_id);

-- ── Messages ─────────────────────────────────────────────────────────────────

CREATE TABLE IF NOT EXISTS messages (
    id                UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    conversation_id   UUID NOT NULL REFERENCES conversations(id) ON DELETE CASCADE,
    role              message_role NOT NULL,
    content           TEXT NOT NULL,
    detected_emotion  TEXT,
    emotion_confidence REAL CHECK (emotion_confidence >= 0 AND emotion_confidence <= 1),
    created_at        TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_messages_conversation ON messages(conversation_id);
CREATE INDEX IF NOT EXISTS idx_messages_created ON messages(created_at DESC);

-- ── 7D Emotional States ──────────────────────────────────────────────────────

CREATE TABLE IF NOT EXISTS emotional_states (
    id                      UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id                 UUID NOT NULL REFERENCES profiles(id) ON DELETE CASCADE,
    message_id              UUID REFERENCES messages(id) ON DELETE SET NULL,
    stress                  REAL NOT NULL CHECK (stress >= 0 AND stress <= 1),
    anxiety                 REAL NOT NULL CHECK (anxiety >= 0 AND anxiety <= 1),
    depressive_affect       REAL NOT NULL CHECK (depressive_affect >= 0 AND depressive_affect <= 1),
    positive_affect         REAL NOT NULL CHECK (positive_affect >= 0 AND positive_affect <= 1),
    cognitive_clarity       REAL NOT NULL CHECK (cognitive_clarity >= 0 AND cognitive_clarity <= 1),
    social_connectedness    REAL NOT NULL CHECK (social_connectedness >= 0 AND social_connectedness <= 1),
    motivation              REAL NOT NULL CHECK (motivation >= 0 AND motivation <= 1),
    created_at              TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_emotional_states_user ON emotional_states(user_id);
CREATE INDEX IF NOT EXISTS idx_emotional_states_created ON emotional_states(created_at DESC);

-- ── Emotion History ──────────────────────────────────────────────────────────

CREATE TABLE IF NOT EXISTS emotion_history (
    id                UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id           UUID NOT NULL REFERENCES profiles(id) ON DELETE CASCADE,
    message_id        UUID REFERENCES messages(id) ON DELETE SET NULL,
    emotion           TEXT NOT NULL,
    confidence        REAL NOT NULL CHECK (confidence >= 0 AND confidence <= 1),
    probabilities     JSONB,
    classifier        TEXT DEFAULT 'heuristic',
    emotional_state_id UUID REFERENCES emotional_states(id) ON DELETE SET NULL,
    burnout_score     REAL DEFAULT 0,
    burnout_level     burnout_level DEFAULT 'Low',
    created_at        TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

ALTER TABLE emotion_history ADD COLUMN IF NOT EXISTS burnout_score REAL DEFAULT 0;
ALTER TABLE emotion_history ADD COLUMN IF NOT EXISTS burnout_level burnout_level DEFAULT 'Low';
ALTER TABLE emotion_history ADD COLUMN IF NOT EXISTS interaction_number INTEGER;
ALTER TABLE emotion_history ADD COLUMN IF NOT EXISTS user_message TEXT;
ALTER TABLE emotion_history ADD COLUMN IF NOT EXISTS recommendation TEXT;
ALTER TABLE emotion_history ADD COLUMN IF NOT EXISTS burnout_risk TEXT;

CREATE INDEX IF NOT EXISTS idx_emotion_history_user ON emotion_history(user_id);
CREATE INDEX IF NOT EXISTS idx_emotion_history_emotion ON emotion_history(emotion);

-- ── Burnout Predictions ──────────────────────────────────────────────────────

CREATE TABLE IF NOT EXISTS burnout_predictions (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id         UUID NOT NULL REFERENCES profiles(id) ON DELETE CASCADE,
    message_id      UUID REFERENCES messages(id) ON DELETE SET NULL,
    level           burnout_level NOT NULL,
    score           REAL NOT NULL CHECK (score >= 0 AND score <= 1),
    confidence      REAL NOT NULL CHECK (confidence >= 0 AND confidence <= 1),
    forecast_7d     REAL CHECK (forecast_7d >= 0 AND forecast_7d <= 1),
    drift_slopes    JSONB,
    explanations    JSONB,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_burnout_user ON burnout_predictions(user_id);
CREATE INDEX IF NOT EXISTS idx_burnout_level ON burnout_predictions(level);

-- ── Recommendations ──────────────────────────────────────────────────────────

CREATE TABLE IF NOT EXISTS recommendations (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id         UUID NOT NULL REFERENCES profiles(id) ON DELETE CASCADE,
    burnout_id      UUID REFERENCES burnout_predictions(id) ON DELETE SET NULL,
    rec_id          TEXT NOT NULL,
    title           TEXT NOT NULL,
    category        TEXT NOT NULL,
    description     TEXT NOT NULL,
    impact          TEXT,
    priority        recommendation_priority NOT NULL DEFAULT 'Medium',
    duration        TEXT,
    icon            TEXT,
    is_completed    BOOLEAN DEFAULT FALSE,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_recommendations_user ON recommendations(user_id);

-- ── Updated-at trigger ───────────────────────────────────────────────────────

CREATE OR REPLACE FUNCTION update_updated_at()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

DO $$ BEGIN
  CREATE TRIGGER profiles_updated_at
    BEFORE UPDATE ON profiles
    FOR EACH ROW EXECUTE FUNCTION update_updated_at();
EXCEPTION WHEN duplicate_object THEN NULL; END $$;

DO $$ BEGIN
  CREATE TRIGGER conversations_updated_at
    BEFORE UPDATE ON conversations
    FOR EACH ROW EXECUTE FUNCTION update_updated_at();
EXCEPTION WHEN duplicate_object THEN NULL; END $$;

-- ── Seed demo accounts (stable UUIDs used by the FastAPI backend) ────────────
-- password hashes are bcrypt for student123 / admin123 (set by backend on first run if missing)

INSERT INTO profiles (id, name, email, college, department, role)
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
  name = EXCLUDED.name,
  college = EXCLUDED.college,
  department = EXCLUDED.department,
  role = EXCLUDED.role;

-- Optional: enable RLS (service role key still bypasses it)
ALTER TABLE profiles ENABLE ROW LEVEL SECURITY;
ALTER TABLE conversations ENABLE ROW LEVEL SECURITY;
ALTER TABLE messages ENABLE ROW LEVEL SECURITY;
ALTER TABLE emotional_states ENABLE ROW LEVEL SECURITY;
ALTER TABLE emotion_history ENABLE ROW LEVEL SECURITY;
ALTER TABLE burnout_predictions ENABLE ROW LEVEL SECURITY;
ALTER TABLE recommendations ENABLE ROW LEVEL SECURITY;
