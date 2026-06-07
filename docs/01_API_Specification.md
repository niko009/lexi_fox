---
title: API Specification
status: active
updated: 2026-06-02
---

# API Specification

## Подход
API должно быть простым REST API без лишней универсальности.

Ориентир:
- один frontend
- один backend
- один разработчик

## 1. Telegram Auth

### `POST /api/auth/telegram`
Проверяет `initData` и создаёт пользователя, если он новый.

Request:
```json
{
  "init_data": "telegram-init-data"
}
```

Response:
```json
{
  "user_id": "uuid",
  "profile_exists": true
}
```

## 2. Profile

### `GET /api/profile`
Возвращает текущий профиль.

### `POST /api/profile`
Создаёт или обновляет профиль.

Request:
```json
{
  "profile_type": "adult",
  "display_name": "Misha",
  "level": "beginner"
}
```

## 3. Daily Lesson

### `GET /api/lessons/today`
Возвращает урок дня. Если урок на сегодня ещё не создан, backend создаёт его.

Response:
```json
{
  "lesson_id": "uuid",
  "title": "My first school phrases",
  "status": "new",
  "daily_goal": {
    "target_words": 5,
    "target_speaking": 2,
    "target_dialogues": 1
  },
  "activities": []
}
```

### `POST /api/lessons/{lesson_id}/complete`
Завершает урок и пересчитывает XP/streak.

## 4. TTS

### `POST /api/speech/tts`
Генерирует аудио для фразы.

Request:
```json
{
  "text": "I am at school"
}
```

Response:
- audio stream

## 5. STT

### `POST /api/speech/stt`
Принимает аудио и возвращает распознанный текст.

Response:
```json
{
  "text": "I am at school",
  "confidence": 0.92
}
```

## 6. Speaking Check

### `POST /api/speaking/check`
Главный endpoint speaking-цикла.

Request:
```json
{
  "lesson_id": "uuid",
  "expected_text": "I am at school",
  "audio_upload_id": "temp-audio-id"
}
```

Response:
```json
{
  "recognized_text": "I am school",
  "score": 72,
  "feedback": "Нужно добавить am: I am at school.",
  "error_tags": ["missing_verb"]
}
```

## 7. AI Dialogue

### `POST /api/dialogue/start`
Запускает короткий диалог.

Request:
```json
{
  "lesson_id": "uuid",
  "topic": "school"
}
```

### `POST /api/dialogue/{session_id}/turn`
Принимает реплику пользователя и возвращает следующую реплику AI.

Response:
```json
{
  "user_text": "I go to school",
  "feedback": "Хорошо. Можно ещё сказать: I go to school every day.",
  "ai_reply": "What do you do at school?",
  "done": false
}
```

## 8. Vocabulary

### `GET /api/vocabulary`
Возвращает слова пользователя.

### `GET /api/vocabulary/problem`
Возвращает problem words.

## 9. Progress

### `GET /api/progress`
Возвращает краткую сводку.

Response:
```json
{
  "level": "beginner",
  "level_number": 3,
  "level_progress_xp": 120,
  "next_level_xp": 250,
  "current_streak": 3,
  "total_xp": 120,
  "learned_words": 18,
  "problem_words": 5,
  "daily_goal_completed": false,
  "comparison_hint": "Ты говоришь лучше чем у 62% пользователей твоего уровня.",
  "recent_achievements": [
    "First Lesson"
  ]
}
```

### `GET /api/goals/today`
Возвращает ежедневную цель и текущий прогресс по ней.

### `GET /api/achievements`
Возвращает список достижений и прогресс по ним.

## Что не делаем в API MVP
- versioned public API platform
- graphql
- websocket API
- admin API
- billing API
- teacher API
- parent API

## Принцип
Если endpoint не нужен для главного пользовательского сценария, его не должно быть в MVP 0.1.
