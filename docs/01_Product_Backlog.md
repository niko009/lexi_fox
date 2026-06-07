---
title: Product Backlog
status: active
updated: 2026-06-02
---

# Product Backlog

## Приоритеты
- `P0` — без этого MVP не работает
- `P1` — полезно, если останется время
- `P2` — после запуска

## P0

## 1. Telegram вход
- валидировать `initData`
- создать пользователя по `telegram_user_id`
- хранить базовый Telegram профиль

## 2. Профиль пользователя
- выбор `adult` или `child`
- выбор стартового уровня
- сохранение профиля

## 3. Урок дня
- backend создаёт урок на дату
- frontend показывает урок
- урок можно пройти до конца
- урок собран из JSON-шаблона + problem words + AI personalization

## 4. Listening
- проиграть фразу
- показать текст при необходимости

## 5. Speaking
- записать аудио
- отправить на backend
- распознать речь
- сравнить с expected phrase
- вернуть feedback

## 6. AI feedback
- коротко объяснить ошибку
- предложить правильную форму
- дать один дополнительный пример

## 7. AI dialogue
- старт темы
- 3–5 ходов
- сохранение истории

## 8. Vocabulary memory
- сохранить новые слова
- выделить problem words
- вернуть problem words в следующих уроках

## 9. Progress memory
- сохранить историю уроков
- сохранить XP
- сохранить streak
- сохранить уровень и прогресс до следующего уровня
- сохранить последние ошибки

## 10. Daily goal
- рассчитывать цель на день
- показывать её до урока
- обновлять прогресс по мере выполнения
- показывать завершение цели

## 11. Progression system
- формальное начисление XP
- расчёт игрового уровня
- прогресс до следующего уровня
- показ level up

## 12. Achievements
- первое достижение после первого урока
- прогресс по достижениям
- показ новых достижений на end-of-lesson screen

## 13. Character layer
- приветствие от LexiFox
- сообщения LexiFox в speaking feedback
- сообщение LexiFox после урока

## 14. Lightweight competition feeling
- comparison hint вида “лучше чем у X% пользователей твоего уровня”
- скрывать блок, если данных недостаточно

## 15. Deploy
- Vercel frontend
- Render backend
- Supabase PostgreSQL

## P1
- ручная кнопка “ещё один похожий speaking prompt”
- более красивая progress summary
- больше тем для AI dialogue
- тонкая настройка child feedback
- больше шаблонов daily goal

## P2
- детальная аналитика
- импорт внешних словарных списков
- экспорт истории

## Acceptance checklist
- новый пользователь доходит до первого speaking-упражнения
- STT возвращает текст
- backend сохраняет ошибку
- на следующий день урок снова доступен
- problem words реально появляются повторно
- XP и streak пересчитываются после завершения урока
- daily goal корректно закрывается
- после урока виден рост уровня
- после первого урока открывается First Lesson
- achievements показывают прогресс до цели
- сообщение от LexiFox появляется в ключевых точках

## Что вычеркнуто из backlog MVP 0.1
- tutor flows
- admin tools
- billing
- leaderboard
- badges
- challenges
- parent dashboard
