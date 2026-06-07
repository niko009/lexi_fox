---
title: Data Model
status: active
updated: 2026-06-02
---

# Data Model

## Подход
Модель данных должна поддерживать только то, что реально нужно для MVP 0.1:
- вход через Telegram
- профиль пользователя
- урок дня
- попытки по активностям
- словарь
- AI-диалоги
- XP и streak

## Таблицы

## 1. users
Основной пользователь Telegram.

Поля:
- `id`
- `telegram_user_id`
- `telegram_username`
- `first_name`
- `created_at`
- `updated_at`

## 2. user_profiles
Хранит выбранный режим и учебные настройки.

Поля:
- `id`
- `user_id`
- `profile_type` (`adult` | `child`)
- `display_name`
- `level` (`beginner` | `elementary` | `intermediate`)
- `ui_language` (`ru`)
- `current_streak`
- `total_xp`
- `current_level_number`
- `level_progress_xp`
- `next_level_xp`
- `last_lesson_date`
- `created_at`
- `updated_at`

## 3. daily_lessons
Сгенерированный или собранный урок на день.

Поля:
- `id`
- `user_id`
- `lesson_date`
- `level`
- `title`
- `lesson_payload_json`
- `status` (`new` | `in_progress` | `completed`)
- `created_at`
- `completed_at`

## 4. activity_attempts
Все попытки внутри урока.

Поля:
- `id`
- `daily_lesson_id`
- `activity_type` (`listening` | `speaking` | `vocabulary` | `dialogue`)
- `prompt_text`
- `expected_answer`
- `user_answer_text`
- `score`
- `feedback_text`
- `error_tags_json`
- `created_at`

## 5. vocabulary_items
Канонический словарь слов.

Поля:
- `id`
- `word`
- `translation`
- `example_text`
- `level`
- `created_at`

## 6. user_vocabulary
Связка пользователя со словами.

Поля:
- `id`
- `user_id`
- `vocabulary_item_id`
- `status` (`new` | `learning` | `learned` | `problem`)
- `times_seen`
- `times_correct`
- `times_wrong`
- `last_seen_at`
- `updated_at`

## 7. ai_dialogue_sessions
Сессии короткого диалога.

Поля:
- `id`
- `user_id`
- `daily_lesson_id`
- `topic`
- `status`
- `summary_text`
- `created_at`
- `completed_at`

## 8. ai_dialogue_turns
Отдельные ходы диалога.

Поля:
- `id`
- `session_id`
- `speaker` (`ai` | `user`)
- `text`
- `stt_confidence`
- `feedback_text`
- `created_at`

## 9. user_memory
Упрощённая агрегированная память о пользователе.

Поля:
- `id`
- `user_id`
- `problem_words_json`
- `recent_errors_json`
- `preferred_topics_json`
- `last_ai_summary`
- `updated_at`

## 10. daily_goals
Ежедневная цель пользователя.

Поля:
- `id`
- `user_id`
- `date`
- `target_words`
- `target_speaking`
- `target_dialogues`
- `done_words`
- `done_speaking`
- `done_dialogues`
- `completed`
- `created_at`
- `updated_at`

## 11. daily_stats
Простой агрегат по дням.

Поля:
- `id`
- `user_id`
- `date`
- `xp_earned`
- `completed_lesson`
- `new_words_count`
- `speaking_attempts_count`
- `ai_dialogue_turns_count`
- `created_at`

## 12. achievements
Справочник достижений MVP.

Поля:
- `id`
- `code`
- `title`
- `description`
- `target_value`
- `metric_type`
- `created_at`

## 13. user_achievements
Прогресс пользователя по достижениям.

Поля:
- `id`
- `user_id`
- `achievement_id`
- `progress_value`
- `unlocked`
- `unlocked_at`
- `created_at`
- `updated_at`

## Что сознательно не моделируем
- родителей
- детей как отдельные управляемые сущности
- преподавателей
- команды
- подписки
- entitlement
- moderation cases
- audit events
- leaderboard

## Минимальные индексы
- `users.telegram_user_id`
- `daily_lessons.user_id + lesson_date`
- `activity_attempts.daily_lesson_id`
- `user_vocabulary.user_id + vocabulary_item_id`
- `daily_stats.user_id + date`

## Практическое правило
Если сущность не помогает:
- отдать урок дня
- принять голосовой ответ
- сохранить прогресс

то она не нужна в MVP 0.1.
