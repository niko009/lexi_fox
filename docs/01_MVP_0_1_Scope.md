---
title: MVP 0.1 Scope
status: active
updated: 2026-06-02
---

# MVP 0.1 Scope

## Платформа
Только:
- Telegram Mini App

Не входит:
- отдельный Android app
- отдельный iOS app
- desktop app
- отдельный web-продукт вне Telegram

## Технологический стек
### Frontend
- React
- TypeScript
- Telegram Mini App SDK

### Backend
- FastAPI

### Database
- PostgreSQL

### AI и голос
- LLM: Gemini Flash
- запасной LLM: OpenRouter
- TTS: edge-tts
- STT: Whisper API
- запасной STT: Faster-Whisper

### Деплой
- Vercel: frontend
- Render: backend
- Supabase: PostgreSQL

## Что входит в MVP 0.1
### Профиль
- первый запуск через Telegram
- создание одного пользовательского профиля
- выбор режима:
  - взрослый
  - ребёнок
- хранение текущего уровня
- хранение прогресса до следующего уровня
- единый персонаж LexiFox во всех основных сценариях

### Обучение
- урок дня
- словарь
- speaking
- listening
- AI-диалог

### Голосовой цикл
- TTS
- STT
- оценка ответа
- feedback

### Память о прогрессе
- выученные слова
- проблемные слова
- ошибки
- текущий уровень
- история занятий

### Адаптация
- AI объясняет ошибки
- AI генерирует дополнительные упражнения
- AI ведёт короткий диалог
- AI адаптирует следующий урок по памяти о пользователе

### Лёгкая мотивация
- XP
- streak
- daily goal
- уровень пользователя
- прогресс до следующего уровня
- achievements
- сообщение от LexiFox после урока
- блок “лучше чем X% пользователей твоего уровня”, если данные доступны

## Что не входит в MVP 0.1
### Полностью исключено
- tutor
- teacher dashboard
- admin panel
- backoffice
- moderation queue
- billing
- subscriptions
- premium
- entitlement
- family billing
- parent dashboard
- support tools
- audit events
- CMS
- content publishing workflow
- localization management
- push notifications
- referral system
- social graph
- friend system
- leaderboard
- weekly seasons
- challenges
- badges

## Упрощения ради запуска
### Вместо сложного placement test
В MVP 0.1:
- пользователь выбирает стартовый уровень вручную
- уровни: `Beginner`, `Elementary`, `Intermediate`
- система потом корректирует сложность по результатам

### Вместо большой контентной системы
В MVP 0.1:
- урок дня собирается из простых шаблонов
- часть заданий генерируется AI на лету
- контент хранится в коде и JSON, без CMS
- полностью AI-сгенерированные уроки не используются

### Вместо нескольких ролей
В MVP 0.1:
- один пользователь = один Telegram user
- у аккаунта есть `profile_type`
- никаких отдельных кабинетов

## Definition of Done для MVP 0.1
MVP 0.1 готов, если:
- Telegram Mini App открывается без ручных костылей
- пользователь выбирает профиль и уровень
- урок дня проходит до конца
- speaking работает через `TTS -> STT -> feedback`
- AI-диалог работает хотя бы в коротком формате
- слова, ошибки и история реально сохраняются в PostgreSQL
- при повторном входе пользователь видит свой прогресс, streak и daily goal
- после урока пользователь получает понятную мотивационную сводку
- после первого урока пользователь получает XP, прогресс уровня и первое достижение
