---
title: LexiFox Docs Index
status: active
updated: 2026-06-02
---

# LexiFox Docs Index

## Что это
Эта документация описывает **реальный MVP 0.1**, который один разработчик может собрать за **10–14 дней**.

Это не SaaS-документация.

Это не стартап-архитектура.

Это не продукт для инвесторов.

Это план запуска **первого работающего Telegram Mini App**, которым ребёнок сможет пользоваться через 2 недели.

## Главный принцип
Если функция не помогает реализовать этот сценарий, она не входит в MVP 0.1:

1. Открыть Telegram Mini App
2. Выбрать профиль
3. Получить урок дня
4. Прослушать фразу
5. Повторить голосом
6. Получить исправление
7. Поговорить с AI
8. Получить новые слова
9. Сохранить прогресс
10. Вернуться завтра

## Документы
1. [[01_Product_Vision]]
2. [[01_MVP_0_1_Scope]]
3. [[01_Character_Design]]
4. [[01_User_Flows]]
5. [[01_Learning_System]]
6. [[01_Lesson_Generation_Strategy]]
7. [[01_Progression_System]]
8. [[01_System_Architecture]]
9. [[01_Data_Model]]
10. [[01_API_Specification]]
11. [[01_Roadmap]]
12. [[01_Product_Backlog]]
13. [[MVP_0_2]]
14. [[MVP_0_3]]

## Что зафиксировано для MVP 0.1
- Платформа: `Telegram Mini App`
- Frontend: `React + TypeScript`
- Backend: `FastAPI`
- Database: `PostgreSQL`
- Архитектура: `монолит`
- TTS: `edge-tts`
- STT: `Whisper API` как основной путь, `Faster-Whisper` как запасной
- LLM: `Gemini Flash` как основной путь, `OpenRouter` как запасной
- Хранение прогресса: `PostgreSQL`
- Деплой: `Vercel + Render + Supabase`
- Персонаж продукта: `LexiFox` как единый виртуальный наставник
- Мотивация: `daily goal + XP + streak + level progress + achievements`

## Что намеренно не входит в MVP 0.1
- tutor
- teacher workflows
- admin panel
- backoffice
- billing
- subscriptions
- entitlement
- parent dashboard
- child management
- moderation queue
- leaderboard
- challenges
- badges
- mobile apps вне Telegram
- social graph
- friend system

## Как читать
- Сначала: [[01_MVP_0_1_Scope]]
- Потом: [[01_Character_Design]], [[01_User_Flows]], [[01_Lesson_Generation_Strategy]], [[01_Progression_System]]
- Затем: [[01_System_Architecture]], [[01_Data_Model]], [[01_API_Specification]]
- После этого: [[01_Roadmap]] и [[01_Product_Backlog]]
