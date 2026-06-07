CREATE EXTENSION IF NOT EXISTS pgcrypto;

CREATE TABLE users (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    telegram_user_id BIGINT NOT NULL UNIQUE,
    telegram_username TEXT,
    first_name TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE user_profiles (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    profile_type TEXT NOT NULL CHECK (profile_type IN ('adult', 'child')),
    display_name TEXT NOT NULL,
    level TEXT NOT NULL CHECK (level IN ('beginner', 'elementary', 'intermediate')),
    ui_language TEXT NOT NULL DEFAULT 'ru' CHECK (ui_language IN ('ru')),
    current_streak INTEGER NOT NULL DEFAULT 0 CHECK (current_streak >= 0),
    total_xp INTEGER NOT NULL DEFAULT 0 CHECK (total_xp >= 0),
    current_level_number INTEGER NOT NULL DEFAULT 1 CHECK (current_level_number >= 1),
    level_progress_xp INTEGER NOT NULL DEFAULT 0 CHECK (level_progress_xp >= 0),
    next_level_xp INTEGER NOT NULL DEFAULT 100 CHECK (next_level_xp > 0),
    last_lesson_date DATE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    UNIQUE (user_id)
);

CREATE INDEX ix_user_profiles_user_id ON user_profiles(user_id);

CREATE TABLE daily_lessons (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    lesson_date DATE NOT NULL,
    level TEXT NOT NULL CHECK (level IN ('beginner', 'elementary', 'intermediate')),
    title TEXT NOT NULL,
    lesson_payload_json JSONB NOT NULL,
    status TEXT NOT NULL CHECK (status IN ('new', 'in_progress', 'completed')),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    completed_at TIMESTAMPTZ,
    UNIQUE (user_id, lesson_date)
);

CREATE INDEX ix_daily_lessons_user_id ON daily_lessons(user_id);
CREATE INDEX ix_daily_lessons_lesson_date ON daily_lessons(lesson_date);

CREATE TABLE activity_attempts (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    daily_lesson_id UUID NOT NULL REFERENCES daily_lessons(id) ON DELETE CASCADE,
    activity_type TEXT NOT NULL CHECK (activity_type IN ('listening', 'speaking', 'vocabulary', 'dialogue')),
    prompt_text TEXT NOT NULL,
    expected_answer TEXT,
    user_answer_text TEXT,
    score INTEGER CHECK (score >= 0 AND score <= 100),
    feedback_text TEXT,
    error_tags_json JSONB NOT NULL DEFAULT '[]'::jsonb,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX ix_activity_attempts_daily_lesson_id ON activity_attempts(daily_lesson_id);
CREATE INDEX ix_activity_attempts_activity_type ON activity_attempts(activity_type);

CREATE TABLE vocabulary_items (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    word TEXT NOT NULL,
    translation TEXT NOT NULL,
    example_text TEXT,
    level TEXT NOT NULL CHECK (level IN ('beginner', 'elementary', 'intermediate')),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    UNIQUE (word, level)
);

CREATE TABLE user_vocabulary (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    vocabulary_item_id UUID NOT NULL REFERENCES vocabulary_items(id) ON DELETE CASCADE,
    status TEXT NOT NULL CHECK (status IN ('new', 'learning', 'learned', 'problem')),
    times_seen INTEGER NOT NULL DEFAULT 0 CHECK (times_seen >= 0),
    times_correct INTEGER NOT NULL DEFAULT 0 CHECK (times_correct >= 0),
    times_wrong INTEGER NOT NULL DEFAULT 0 CHECK (times_wrong >= 0),
    last_seen_at TIMESTAMPTZ,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    UNIQUE (user_id, vocabulary_item_id)
);

CREATE INDEX ix_user_vocabulary_user_id ON user_vocabulary(user_id);
CREATE INDEX ix_user_vocabulary_vocabulary_item_id ON user_vocabulary(vocabulary_item_id);
CREATE INDEX ix_user_vocabulary_status ON user_vocabulary(status);

CREATE TABLE ai_dialogue_sessions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    daily_lesson_id UUID REFERENCES daily_lessons(id) ON DELETE SET NULL,
    topic TEXT NOT NULL,
    status TEXT NOT NULL CHECK (status IN ('new', 'in_progress', 'completed')),
    summary_text TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    completed_at TIMESTAMPTZ
);

CREATE INDEX ix_ai_dialogue_sessions_user_id ON ai_dialogue_sessions(user_id);
CREATE INDEX ix_ai_dialogue_sessions_daily_lesson_id ON ai_dialogue_sessions(daily_lesson_id);

CREATE TABLE ai_dialogue_turns (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    session_id UUID NOT NULL REFERENCES ai_dialogue_sessions(id) ON DELETE CASCADE,
    speaker TEXT NOT NULL CHECK (speaker IN ('ai', 'user')),
    text TEXT NOT NULL,
    stt_confidence NUMERIC(5,4),
    feedback_text TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX ix_ai_dialogue_turns_session_id ON ai_dialogue_turns(session_id);

CREATE TABLE user_memory (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    problem_words_json JSONB NOT NULL DEFAULT '[]'::jsonb,
    recent_errors_json JSONB NOT NULL DEFAULT '[]'::jsonb,
    preferred_topics_json JSONB NOT NULL DEFAULT '[]'::jsonb,
    last_ai_summary TEXT,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    UNIQUE (user_id)
);

CREATE INDEX ix_user_memory_user_id ON user_memory(user_id);

CREATE TABLE daily_goals (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    date DATE NOT NULL,
    target_words INTEGER NOT NULL DEFAULT 5 CHECK (target_words >= 0),
    target_speaking INTEGER NOT NULL DEFAULT 2 CHECK (target_speaking >= 0),
    target_dialogues INTEGER NOT NULL DEFAULT 1 CHECK (target_dialogues >= 0),
    done_words INTEGER NOT NULL DEFAULT 0 CHECK (done_words >= 0),
    done_speaking INTEGER NOT NULL DEFAULT 0 CHECK (done_speaking >= 0),
    done_dialogues INTEGER NOT NULL DEFAULT 0 CHECK (done_dialogues >= 0),
    completed BOOLEAN NOT NULL DEFAULT FALSE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    UNIQUE (user_id, date)
);

CREATE INDEX ix_daily_goals_user_id ON daily_goals(user_id);
CREATE INDEX ix_daily_goals_date ON daily_goals(date);

CREATE TABLE daily_stats (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    date DATE NOT NULL,
    xp_earned INTEGER NOT NULL DEFAULT 0 CHECK (xp_earned >= 0),
    completed_lesson BOOLEAN NOT NULL DEFAULT FALSE,
    new_words_count INTEGER NOT NULL DEFAULT 0 CHECK (new_words_count >= 0),
    speaking_attempts_count INTEGER NOT NULL DEFAULT 0 CHECK (speaking_attempts_count >= 0),
    ai_dialogue_turns_count INTEGER NOT NULL DEFAULT 0 CHECK (ai_dialogue_turns_count >= 0),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    UNIQUE (user_id, date)
);

CREATE INDEX ix_daily_stats_user_id ON daily_stats(user_id);
CREATE INDEX ix_daily_stats_date ON daily_stats(date);

CREATE TABLE achievements (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    code TEXT NOT NULL UNIQUE,
    title TEXT NOT NULL,
    description TEXT NOT NULL,
    target_value INTEGER NOT NULL CHECK (target_value > 0),
    metric_type TEXT NOT NULL CHECK (metric_type IN (
        'lessons_completed',
        'words_learned',
        'dialogues_completed',
        'speaking_completed',
        'streak_days'
    )),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE user_achievements (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    achievement_id UUID NOT NULL REFERENCES achievements(id) ON DELETE CASCADE,
    progress_value INTEGER NOT NULL DEFAULT 0 CHECK (progress_value >= 0),
    unlocked BOOLEAN NOT NULL DEFAULT FALSE,
    unlocked_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    UNIQUE (user_id, achievement_id)
);

CREATE INDEX ix_user_achievements_user_id ON user_achievements(user_id);
CREATE INDEX ix_user_achievements_achievement_id ON user_achievements(achievement_id);
CREATE INDEX ix_user_achievements_unlocked ON user_achievements(unlocked);

-- Notes for implementation:
-- 1. achievements seed data is intentionally NOT included here; add via a separate app task or migration seed.
-- 2. comparison_hint ("better than X%") should be computed from daily_stats/activity_attempts or disabled when data is insufficient.
-- 3. This file is a reference bootstrap schema for MVP 0.1 and should remain compatible with Alembic-first implementation.

