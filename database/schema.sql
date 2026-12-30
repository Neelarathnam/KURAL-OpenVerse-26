-- =============================================================================
-- KURAL Database Schema — Supabase / PostgreSQL
-- Explainable Emotion-Aware Conversational AI for Academic Burnout Prediction
-- =============================================================================
-- Run via Supabase SQL Editor or: psql -f schema.sql
-- All tables use Row Level Security (RLS) for multi-tenant student data isolation.
-- =============================================================================

-- Extensions
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pgcrypto";

-- ── Custom types ─────────────────────────────────────────────────────────────

DO $$ BEGIN
  CREATE TYPE user_role AS ENUM ('student', 'admin');
EXCEPTION WHEN duplicate_object THEN NULL; END $$;

DO $$ BEGIN
  CREATE TYPE burnout_level AS ENUM ('Low', 'Mild', 'Moderate', 'High');
EXCEPTION WHEN duplicate_object THEN NULL; END $$;

DO $$ BEGIN
  CREATE TYPE message_role AS ENUM ('user', 'assistant');
EXCEPTION WHEN duplicate_object THEN NULL; END $$;

DO $$ BEGIN
  CREATE TYPE recommendation_priority AS ENUM ('High', 'Medium', 'Low');
EXCEPTION WHEN duplicate_object THEN NULL; END $$;

-- ── Profiles (extends Supabase auth.users) ───────────────────────────────────

CREATE TABLE IF NOT EXISTS profiles (
    id            UUID PRIMARY KEY REFERENCES auth.users(id) ON DELETE CASCADE,
    name          TEXT NOT NULL,
    email         TEXT NOT NULL UNIQUE,
    college       TEXT,
    department    TEXT,
    role          user_role NOT NULL DEFAULT 'student',
    created_at    TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at    TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_profiles_email ON profiles(email);
CREATE INDEX IF NOT EXISTS idx_profiles_role ON profiles(role);

-- ── Conversations ────────────────────────────────────────────────────────────

CREATE TABLE IF NOT EXISTS conversations (
    id            UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id       UUID NOT NULL REFERENCES profiles(id) ON DELETE CASCADE,
    title         TEXT,
    drift_state   TEXT,
    vector        JSONB,
    created_at    TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at    TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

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

-- ── Emotion History (per-interaction log) ────────────────────────────────────

CREATE TABLE IF NOT EXISTS emotion_history (
    id                UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id           UUID NOT NULL REFERENCES profiles(id) ON DELETE CASCADE,
    message_id        UUID REFERENCES messages(id) ON DELETE SET NULL,
    emotion           TEXT NOT NULL,
    confidence        REAL NOT NULL CHECK (confidence >= 0 AND confidence <= 1),
    probabilities     JSONB,
    classifier        TEXT DEFAULT 'heuristic',
    emotional_state_id UUID REFERENCES emotional_states(id) ON DELETE SET NULL,
    created_at        TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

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

-- =============================================================================
-- ROW LEVEL SECURITY (RLS)
-- =============================================================================

ALTER TABLE profiles ENABLE ROW LEVEL SECURITY;
ALTER TABLE conversations ENABLE ROW LEVEL SECURITY;
ALTER TABLE messages ENABLE ROW LEVEL SECURITY;
ALTER TABLE emotional_states ENABLE ROW LEVEL SECURITY;
ALTER TABLE emotion_history ENABLE ROW LEVEL SECURITY;
ALTER TABLE burnout_predictions ENABLE ROW LEVEL SECURITY;
ALTER TABLE recommendations ENABLE ROW LEVEL SECURITY;

-- ── Profiles policies ────────────────────────────────────────────────────────

DROP POLICY IF EXISTS "Users can view own profile" ON profiles;
CREATE POLICY "Users can view own profile" ON profiles FOR SELECT USING (auth.uid() = id);

DROP POLICY IF EXISTS "Users can update own profile" ON profiles;
CREATE POLICY "Users can update own profile" ON profiles FOR UPDATE USING (auth.uid() = id);

DROP POLICY IF EXISTS "Admins can view all profiles" ON profiles;
CREATE POLICY "Admins can view all profiles" ON profiles FOR SELECT
    USING (EXISTS (SELECT 1 FROM profiles p WHERE p.id = auth.uid() AND p.role = 'admin'));

-- ── Conversations policies ───────────────────────────────────────────────────

DROP POLICY IF EXISTS "Users can view own conversations" ON conversations;
CREATE POLICY "Users can view own conversations" ON conversations FOR SELECT USING (auth.uid() = user_id);

DROP POLICY IF EXISTS "Users can insert own conversations" ON conversations;
CREATE POLICY "Users can insert own conversations" ON conversations FOR INSERT WITH CHECK (auth.uid() = user_id);

DROP POLICY IF EXISTS "Users can update own conversations" ON conversations;
CREATE POLICY "Users can update own conversations" ON conversations FOR UPDATE USING (auth.uid() = user_id);

DROP POLICY IF EXISTS "Users can delete own conversations" ON conversations;
CREATE POLICY "Users can delete own conversations" ON conversations FOR DELETE USING (auth.uid() = user_id);

-- ── Messages policies ────────────────────────────────────────────────────────

DROP POLICY IF EXISTS "Users can view messages in own conversations" ON messages;
CREATE POLICY "Users can view messages in own conversations" ON messages FOR SELECT
    USING (EXISTS (SELECT 1 FROM conversations c WHERE c.id = messages.conversation_id AND c.user_id = auth.uid()));

DROP POLICY IF EXISTS "Users can insert messages in own conversations" ON messages;
CREATE POLICY "Users can insert messages in own conversations" ON messages FOR INSERT
    WITH CHECK (EXISTS (SELECT 1 FROM conversations c WHERE c.id = messages.conversation_id AND c.user_id = auth.uid()));

-- ── Emotional states policies ────────────────────────────────────────────────

DROP POLICY IF EXISTS "Users can view own emotional states" ON emotional_states;
CREATE POLICY "Users can view own emotional states" ON emotional_states FOR SELECT USING (auth.uid() = user_id);

DROP POLICY IF EXISTS "Users can insert own emotional states" ON emotional_states;
CREATE POLICY "Users can insert own emotional states" ON emotional_states FOR INSERT WITH CHECK (auth.uid() = user_id);

-- ── Emotion history policies ─────────────────────────────────────────────────

DROP POLICY IF EXISTS "Users can view own emotion history" ON emotion_history;
CREATE POLICY "Users can view own emotion history" ON emotion_history FOR SELECT USING (auth.uid() = user_id);

DROP POLICY IF EXISTS "Users can insert own emotion history" ON emotion_history;
CREATE POLICY "Users can insert own emotion history" ON emotion_history FOR INSERT WITH CHECK (auth.uid() = user_id);

-- ── Burnout predictions policies ─────────────────────────────────────────────

DROP POLICY IF EXISTS "Users can view own burnout predictions" ON burnout_predictions;
CREATE POLICY "Users can view own burnout predictions" ON burnout_predictions FOR SELECT USING (auth.uid() = user_id);

DROP POLICY IF EXISTS "Users can insert own burnout predictions" ON burnout_predictions;
CREATE POLICY "Users can insert own burnout predictions" ON burnout_predictions FOR INSERT WITH CHECK (auth.uid() = user_id);

DROP POLICY IF EXISTS "Admins can view all burnout predictions" ON burnout_predictions;
CREATE POLICY "Admins can view all burnout predictions" ON burnout_predictions FOR SELECT
    USING (EXISTS (SELECT 1 FROM profiles p WHERE p.id = auth.uid() AND p.role = 'admin'));

-- ── Recommendations policies ─────────────────────────────────────────────────

DROP POLICY IF EXISTS "Users can view own recommendations" ON recommendations;
CREATE POLICY "Users can view own recommendations" ON recommendations FOR SELECT USING (auth.uid() = user_id);

DROP POLICY IF EXISTS "Users can insert own recommendations" ON recommendations;
CREATE POLICY "Users can insert own recommendations" ON recommendations FOR INSERT WITH CHECK (auth.uid() = user_id);

DROP POLICY IF EXISTS "Users can update own recommendations" ON recommendations;
CREATE POLICY "Users can update own recommendations" ON recommendations FOR UPDATE USING (auth.uid() = user_id);

-- =============================================================================
-- Auto-create profile on Supabase Auth signup
-- =============================================================================

CREATE OR REPLACE FUNCTION handle_new_user()
RETURNS TRIGGER AS $$
BEGIN
    INSERT INTO public.profiles (id, name, email, role)
    VALUES (
        NEW.id,
        COALESCE(NEW.raw_user_meta_data->>'name', split_part(NEW.email, '@', 1)),
        NEW.email,
        COALESCE((NEW.raw_user_meta_data->>'role')::user_role, 'student')
    );
    RETURN NEW;
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

CREATE OR REPLACE TRIGGER on_auth_user_created
    AFTER INSERT ON auth.users
    FOR EACH ROW EXECUTE FUNCTION handle_new_user();
