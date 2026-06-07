---
title: System Architecture
status: active
updated: 2026-06-02
---

# System Architecture

## Архитектурное решение
Для MVP 0.1 используем **монолит**.

Не используем:
- микросервисы
- event bus
- service-per-domain
- отдельные bounded contexts
- отдельные admin/backend приложения

## Схема
### Frontend
- Telegram Mini App
- React
- TypeScript
- один SPA

### Backend
- один FastAPI backend
- один набор REST endpoints
- одна база PostgreSQL

### Integrations
- Telegram auth via initData
- Gemini Flash или OpenRouter
- edge-tts
- Whisper API или Faster-Whisper

## Почему монолит
Потому что его реально сделать одному разработчику за 10–14 дней.

## Развёртывание
### Frontend
- Vercel

### Backend
- Render

### Database
- Supabase PostgreSQL

## Внутренние модули монолита
Это не сервисы, а просто папки/модули внутри одного backend:
- `auth`
- `profiles`
- `lessons`
- `speech`
- `ai`
- `vocabulary`
- `progress`
- `goals`

## Основной runtime flow
1. Telegram открывает Mini App.
2. Frontend отправляет `initData` на backend.
3. Backend валидирует Telegram user.
4. Frontend запрашивает текущий профиль.
5. Frontend запрашивает урок дня.
6. Backend собирает урок:
   - шаблон по уровню
   - problem words
   - AI-вариации при необходимости
7. Backend рассчитывает daily goal.
8. TTS генерируется сервером.
9. STT вызывается через backend.
10. Backend сохраняет результаты в PostgreSQL.

## Решения ради скорости
### TTS
Использовать `edge-tts` сервером и отдавать audio response напрямую.

### STT
Основной путь: Whisper API.

Причина: быстрее запустить.

`Faster-Whisper` оставить как запасной путь, если захочется снизить стоимость или убрать внешний API позже.

### LLM
Основной путь: Gemini Flash.

Причина: дешево и быстро.

OpenRouter оставить как запасной провайдер.

## Что не делаем в архитектуре MVP
- очереди задач
- отдельный worker-кластер
- object storage для сложных медиа-пайплайнов
- полнотекстовый поиск
- realtime-события
- websocket-архитектуру
- отдельную систему real-time leaderboard

## Безопасность MVP
- Telegram initData validation
- server-side secrets only
- доступ к LLM/TTS/STT только через backend
- простые rate limits на backend
- хранить только то, что нужно для учебной памяти

## Fallback-поведение
### Если TTS не сработал
- показать текст
- дать retry

### Если STT не сработал
- дать перезаписать ответ
- не терять урок

### Если LLM недоступен
- использовать простой шаблонный feedback
- не блокировать завершение урока
- собирать урок только из JSON-шаблона и problem words

## Definition of Done
Архитектура считается достаточной, если:
- весь путь работает через один backend
- не требуется второй runtime для основного продукта
- продукт можно задеплоить и обслуживать одному человеку
