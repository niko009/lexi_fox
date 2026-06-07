import { useEffect, useMemo, useRef, useState } from "react";

import "./app.css";

import {
  authenticateWithTelegram,
  completeLesson,
  getProfile,
  getProgress,
  getTodayLesson,
  sendDialogueTurn,
  speakingCheck,
  startDialogue,
  synthesizeSpeech,
  type DialogueTurnResponse,
  type ProfileResponse,
  type ProfileUpsertRequest,
  type ProgressSummaryResponse,
  type SpeakingCheckResponse,
  type TodayLessonResponse,
  upsertProfile,
} from "../shared/api/client";
import {
  clearStoredDevUserId,
  clearStoredSessionToken,
  getAvailableInitData,
  getStoredDevUserId,
  getSuggestedDisplayName,
  prepareTelegramWebApp,
  storeDevUserId,
  storeSessionToken,
} from "../shared/telegram/webApp";

type AppStatus =
  | "booting"
  | "session_required"
  | "welcome"
  | "profile_setup"
  | "home"
  | "lesson"
  | "lesson_summary"
  | "error";

type SessionMode = "telegram" | "dev" | "none";

type HomeSnapshot = {
  progress: ProgressSummaryResponse;
  lesson: TodayLessonResponse;
};

type NoticeTone = "neutral" | "success";

type Notice = {
  text: string;
  tone: NoticeTone;
};

type LessonSummary = {
  lesson: TodayLessonResponse;
  progress: ProgressSummaryResponse;
  xpGained: number;
  previousLevelNumber: number;
};

type LessonChatMessage = {
  speaker: "ai" | "user";
  text: string;
  feedback?: string;
};

type NormalizedLessonActivity = TodayLessonResponse["activities"][number] & {
  activity_id: string;
};

export function App() {
  const [status, setStatus] = useState<AppStatus>("booting");
  const [sessionMode, setSessionMode] = useState<SessionMode>("none");
  const [userId, setUserId] = useState<string | null>(null);
  const [profile, setProfile] = useState<ProfileResponse | null>(null);
  const [suggestedName, setSuggestedName] = useState("Learner");
  const [errorMessage, setErrorMessage] = useState<string | null>(null);
  const [notice, setNotice] = useState<Notice | null>(null);
  const [isSavingProfile, setIsSavingProfile] = useState(false);
  const [devUserIdInput, setDevUserIdInput] = useState("");
  const [homeSnapshot, setHomeSnapshot] = useState<HomeSnapshot | null>(null);
  const [isRefreshingHome, setIsRefreshingHome] = useState(false);
  const [activeLesson, setActiveLesson] = useState<TodayLessonResponse | null>(null);
  const [lessonStartProgress, setLessonStartProgress] = useState<ProgressSummaryResponse | null>(null);
  const [lessonSummary, setLessonSummary] = useState<LessonSummary | null>(null);

  async function bootstrapApp() {
    setStatus("booting");
    setErrorMessage(null);
    setNotice(null);

    try {
      prepareTelegramWebApp();
      setSuggestedName(getSuggestedDisplayName());

      const initData = getAvailableInitData();
      if (initData) {
        const auth = await authenticateWithTelegram(initData);
        setSessionMode("telegram");
        setUserId(auth.user_id);
        storeDevUserId(auth.user_id);
        storeSessionToken(auth.session_token);

        const nextProfile = await getProfile(auth.user_id);
        setProfile(nextProfile);
        setStatus(nextProfile ? "home" : "welcome");
        return;
      }

      const storedUserId = getStoredDevUserId();
      if (storedUserId) {
        setSessionMode("dev");
        setUserId(storedUserId);
        clearStoredSessionToken();

        const nextProfile = await getProfile(storedUserId);
        setProfile(nextProfile);
        setStatus(nextProfile ? "home" : "welcome");
        return;
      }

      setSessionMode("none");
      setStatus("session_required");
    } catch (error) {
      const message =
        error instanceof Error ? error.message : "Не удалось запустить LexiFox.";
      setErrorMessage(message);
      setStatus("error");
    }
  }

  async function loadHomeSnapshot(currentUserId: string) {
    setIsRefreshingHome(true);

    try {
      const [progress, lesson, nextProfile] = await Promise.all([
        getProgress(currentUserId),
        getTodayLesson(currentUserId),
        getProfile(currentUserId),
      ]);
      setHomeSnapshot({ progress, lesson });

      if (nextProfile) {
        setProfile(nextProfile);
      }
    } catch (error) {
      const message =
        error instanceof Error ? error.message : "Не удалось загрузить домашний экран.";
      setErrorMessage(message);
    } finally {
      setIsRefreshingHome(false);
    }
  }

  useEffect(() => {
    void bootstrapApp();
  }, []);

  useEffect(() => {
    if (status === "home" && userId) {
      void loadHomeSnapshot(userId);
    }
  }, [status, userId]);

  async function handleProfileSubmit(payload: ProfileUpsertRequest) {
    if (!userId) {
      setStatus("session_required");
      return;
    }

    setIsSavingProfile(true);
    setErrorMessage(null);

    try {
      const nextProfile = await upsertProfile(userId, payload);
      setProfile(nextProfile);
      setStatus("home");
    } catch (error) {
      const message =
        error instanceof Error ? error.message : "Не удалось сохранить профиль.";
      setErrorMessage(message);
    } finally {
      setIsSavingProfile(false);
    }
  }

  async function handleConnectDevSession() {
    if (!devUserIdInput.trim()) {
      setErrorMessage("Введите dev user id или откройте приложение в Telegram.");
      return;
    }

    clearStoredSessionToken();
    storeDevUserId(devUserIdInput.trim());
    await bootstrapApp();
  }

  function handleResetDevSession() {
    clearStoredDevUserId();
    clearStoredSessionToken();
    setDevUserIdInput("");
    setProfile(null);
    setUserId(null);
    setHomeSnapshot(null);
    setActiveLesson(null);
    setLessonStartProgress(null);
    setLessonSummary(null);
    void bootstrapApp();
  }

  async function handleOpenLesson() {
    if (!userId) {
      setStatus("session_required");
      return;
    }

    try {
      setErrorMessage(null);
      const lesson = homeSnapshot?.lesson ?? (await getTodayLesson(userId));
      setLessonStartProgress(homeSnapshot?.progress ?? null);
      setLessonSummary(null);
      setActiveLesson(lesson);
      setStatus("lesson");
    } catch (error) {
      const message =
        error instanceof Error ? error.message : "Не удалось открыть урок.";
      setErrorMessage(message);
    }
  }

  async function handleLessonCompleted(completedLesson: TodayLessonResponse) {
    if (!userId) {
      setStatus("session_required");
      return;
    }

    const [progress, nextProfile] = await Promise.all([
      getProgress(userId),
      getProfile(userId),
    ]);

    if (nextProfile) {
      setProfile(nextProfile);
    }

    setHomeSnapshot({
      progress,
      lesson: completedLesson,
    });
    setLessonSummary({
      lesson: completedLesson,
      progress,
      xpGained: Math.max(progress.total_xp - (lessonStartProgress?.total_xp ?? progress.total_xp), 0),
      previousLevelNumber: lessonStartProgress?.level_number ?? progress.level_number,
    });
    setNotice({
      text: "Урок дня завершён. LexiFox сохранил прогресс.",
      tone: "success",
    });
    setActiveLesson(null);
    setStatus("lesson_summary");
  }

  return (
    <main className="app-shell">
      <div className="ambient ambient-left" />
      <div className="ambient ambient-right" />

      {status === "booting" ? <LoadingCard /> : null}

      {status === "session_required" ? (
        <SessionRequiredCard
          devUserIdInput={devUserIdInput}
          errorMessage={errorMessage}
          onChangeDevUserId={setDevUserIdInput}
          onConnectDevSession={() => void handleConnectDevSession()}
          onRetry={() => void bootstrapApp()}
        />
      ) : null}

      {status === "welcome" ? (
        <WelcomeCard
          sessionMode={sessionMode}
          suggestedName={suggestedName}
          onContinue={() => setStatus("profile_setup")}
        />
      ) : null}

      {status === "profile_setup" ? (
        <ProfileSetupCard
          errorMessage={errorMessage}
          initialProfile={profile}
          isSaving={isSavingProfile}
          suggestedName={suggestedName}
          onBack={() => setStatus(profile ? "home" : "welcome")}
          onSubmit={(payload) => void handleProfileSubmit(payload)}
        />
      ) : null}

      {status === "home" && profile ? (
        <HomeCard
          errorMessage={errorMessage}
          homeSnapshot={homeSnapshot}
          isRefreshing={isRefreshingHome}
          notice={notice}
          onOpenSettings={() => setStatus("profile_setup")}
          profile={profile}
          sessionMode={sessionMode}
          onOpenLesson={() => void handleOpenLesson()}
          onRefresh={() => {
            if (userId) {
              void loadHomeSnapshot(userId);
            }
          }}
          onResetDevSession={handleResetDevSession}
        />
      ) : null}

      {status === "lesson" && userId && activeLesson ? (
        <LessonFlowCard
          lesson={activeLesson}
          onBack={() => setStatus("home")}
          onCompleted={(completedLesson) => void handleLessonCompleted(completedLesson)}
          userId={userId}
        />
      ) : null}

      {status === "lesson_summary" && lessonSummary ? (
        <LessonSummaryCard
          summary={lessonSummary}
          onContinue={() => setStatus("home")}
        />
      ) : null}

      {status === "error" ? (
        <ErrorCard
          errorMessage={errorMessage}
          onRetry={() => void bootstrapApp()}
        />
      ) : null}
    </main>
  );
}

function LoadingCard() {
  return (
    <section className="panel panel-loading">
      <p className="panel-eyebrow">LexiFox wakes up</p>
      <h1>Готовим твоего языкового компаньона.</h1>
      <p className="panel-copy">
        Проверяем Telegram-сессию, чтобы сразу открыть нужный сценарий.
      </p>
      <div className="pulse-track">
        <span className="pulse-fill" />
      </div>
    </section>
  );
}

function SessionRequiredCard(props: {
  devUserIdInput: string;
  errorMessage: string | null;
  onChangeDevUserId: (value: string) => void;
  onConnectDevSession: () => void;
  onRetry: () => void;
}) {
  const [aiProvider, setAiProvider] = useState<ProfileUpsertRequest["ai_provider"]>("auto");

  return (
    <section className="panel panel-session">
      <p className="panel-eyebrow">Telegram Mini App</p>
      <h1>Открой LexiFox внутри Telegram.</h1>
      <p className="panel-copy">
        Для боевого входа нужен Telegram `initData`. Для локальной разработки можно
        подключить уже созданный `user_id`.
      </p>

      <div className="choice-block">
        <p className="choice-label">AI provider</p>
        <div className="choice-grid">
          <ChoiceChip
            description="LexiFox ÑÐ°Ð¼ Ð²Ñ‹Ð±Ð¸Ñ€Ð°ÐµÑ‚ Ð´Ð¾ÑÑ‚ÑƒÐ¿Ð½Ñ‹Ð¹ AI."
            isSelected={aiProvider === "auto"}
            label="Auto"
            onClick={() => setAiProvider("auto")}
          />
          <ChoiceChip
            description="Google Gemini Ð´Ð»Ñ Ð¾Ð±Ñ€Ð°Ñ‚Ð½Ð¾Ð¹ ÑÐ²ÑÐ·Ð¸ Ð¸ Ð´Ð¸Ð°Ð»Ð¾Ð³Ð¾Ð²."
            isSelected={aiProvider === "gemini"}
            label="Gemini"
            onClick={() => setAiProvider("gemini")}
          />
          <ChoiceChip
            description="OpenRouter ÐºÐ°Ðº Ð°Ð»ÑŒÑ‚ÐµÑ€Ð½Ð°Ñ‚Ð¸Ð²Ð½Ñ‹Ð¹ LLM-Ð¿Ñ€Ð¾Ð²Ð°Ð¹Ð´ÐµÑ€."
            isSelected={aiProvider === "openrouter"}
            label="OpenRouter"
            onClick={() => setAiProvider("openrouter")}
          />
          <ChoiceChip
            description="Z.AI / GLM Ð´Ð»Ñ ÐºÐ¾Ñ€Ð¾Ñ‚ÐºÐ¸Ñ… Ð¾Ñ‚Ð²ÐµÑ‚Ð¾Ð² LexiFox."
            isSelected={aiProvider === "zai"}
            label="Z.AI"
            onClick={() => setAiProvider("zai")}
          />
        </div>
      </div>

      <div className="action-row">
        <button className="button button-primary" onClick={props.onRetry} type="button">
          Проверить снова
        </button>
      </div>

      <div className="dev-card">
        <label className="field-label" htmlFor="dev-user-id">
          Dev user id
        </label>
        <input
          id="dev-user-id"
          className="text-input"
          onChange={(event) => props.onChangeDevUserId(event.target.value)}
          placeholder="uuid пользователя из backend"
          value={props.devUserIdInput}
        />
        <button
          className="button button-secondary"
          onClick={props.onConnectDevSession}
          type="button"
        >
          Войти в dev mode
        </button>
      </div>

      <div className="choice-block">
        <p className="choice-label">AI provider</p>
        <div className="choice-grid">
          <ChoiceChip
            description="LexiFox ÑÐ°Ð¼ Ð²Ñ‹Ð±Ð¸Ñ€Ð°ÐµÑ‚ Ð´Ð¾ÑÑ‚ÑƒÐ¿Ð½Ñ‹Ð¹ AI."
            isSelected={aiProvider === "auto"}
            label="Auto"
            onClick={() => setAiProvider("auto")}
          />
          <ChoiceChip
            description="Google Gemini Ð´Ð»Ñ Ð¾Ð±Ñ€Ð°Ñ‚Ð½Ð¾Ð¹ ÑÐ²ÑÐ·Ð¸ Ð¸ Ð´Ð¸Ð°Ð»Ð¾Ð³Ð¾Ð²."
            isSelected={aiProvider === "gemini"}
            label="Gemini"
            onClick={() => setAiProvider("gemini")}
          />
          <ChoiceChip
            description="OpenRouter ÐºÐ°Ðº Ð°Ð»ÑŒÑ‚ÐµÑ€Ð½Ð°Ñ‚Ð¸Ð²Ð½Ñ‹Ð¹ LLM-Ð¿Ñ€Ð¾Ð²Ð°Ð¹Ð´ÐµÑ€."
            isSelected={aiProvider === "openrouter"}
            label="OpenRouter"
            onClick={() => setAiProvider("openrouter")}
          />
          <ChoiceChip
            description="Z.AI / GLM Ð´Ð»Ñ ÐºÐ¾Ñ€Ð¾Ñ‚ÐºÐ¸Ñ… Ð¾Ñ‚Ð²ÐµÑ‚Ð¾Ð² LexiFox."
            isSelected={aiProvider === "zai"}
            label="Z.AI"
            onClick={() => setAiProvider("zai")}
          />
        </div>
      </div>

      <div className="choice-block">
        <p className="choice-label">AI provider</p>
        <div className="choice-grid">
          <ChoiceChip
            description="LexiFox ÑÐ°Ð¼ Ð²Ñ‹Ð±Ð¸Ñ€Ð°ÐµÑ‚ Ð´Ð¾ÑÑ‚ÑƒÐ¿Ð½Ñ‹Ð¹ AI."
            isSelected={aiProvider === "auto"}
            label="Auto"
            onClick={() => setAiProvider("auto")}
          />
          <ChoiceChip
            description="Google Gemini Ð´Ð»Ñ Ð¾Ð±Ñ€Ð°Ñ‚Ð½Ð¾Ð¹ ÑÐ²ÑÐ·Ð¸ Ð¸ Ð´Ð¸Ð°Ð»Ð¾Ð³Ð¾Ð²."
            isSelected={aiProvider === "gemini"}
            label="Gemini"
            onClick={() => setAiProvider("gemini")}
          />
          <ChoiceChip
            description="OpenRouter ÐºÐ°Ðº Ð°Ð»ÑŒÑ‚ÐµÑ€Ð½Ð°Ñ‚Ð¸Ð²Ð½Ñ‹Ð¹ LLM-Ð¿Ñ€Ð¾Ð²Ð°Ð¹Ð´ÐµÑ€."
            isSelected={aiProvider === "openrouter"}
            label="OpenRouter"
            onClick={() => setAiProvider("openrouter")}
          />
          <ChoiceChip
            description="Z.AI / GLM Ð´Ð»Ñ ÐºÐ¾Ñ€Ð¾Ñ‚ÐºÐ¸Ñ… Ð¾Ñ‚Ð²ÐµÑ‚Ð¾Ð² LexiFox."
            isSelected={aiProvider === "zai"}
            label="Z.AI"
            onClick={() => setAiProvider("zai")}
          />
        </div>
      </div>

      {props.errorMessage ? <p className="inline-error">{props.errorMessage}</p> : null}
    </section>
  );
}

function WelcomeCard(props: {
  sessionMode: SessionMode;
  suggestedName: string;
  onContinue: () => void;
}) {
  return (
    <section className="panel panel-welcome">
      <div className="hero-badge">LexiFox</div>
      <p className="panel-eyebrow">
        {props.sessionMode === "telegram" ? "Telegram connected" : "Dev preview"}
      </p>
      <h1>
        Привет, {props.suggestedName}. Я ЛексиФокс, и мы начнём английский без скучных
        меню.
      </h1>
      <p className="panel-copy">
        Каждый день у тебя будет короткий урок, голосовая практика и маленькая цель,
        чтобы было видно реальный рост.
      </p>

      <div className="promise-grid">
        <article className="promise-card">
          <strong>Слушай</strong>
          <span>Фразы озвучиваются сразу, без лишних шагов.</span>
        </article>
        <article className="promise-card">
          <strong>Говори</strong>
          <span>Повторяй вслух и получай понятную коррекцию.</span>
        </article>
        <article className="promise-card">
          <strong>Возвращайся</strong>
          <span>XP, streak и достижения будут видны каждый день.</span>
        </article>
      </div>

      <div className="action-row">
        <button className="button button-primary" onClick={props.onContinue} type="button">
          Настроить профиль
        </button>
      </div>
    </section>
  );
}

function ProfileSetupCard(props: {
  errorMessage: string | null;
  initialProfile: ProfileResponse | null;
  isSaving: boolean;
  suggestedName: string;
  onBack: () => void;
  onSubmit: (payload: ProfileUpsertRequest) => void;
}) {
  const [displayName, setDisplayName] = useState(props.initialProfile?.display_name ?? props.suggestedName);
  const [profileType, setProfileType] = useState<ProfileUpsertRequest["profile_type"]>(props.initialProfile?.profile_type ?? "child");
  const [level, setLevel] = useState<ProfileUpsertRequest["level"]>(props.initialProfile?.level ?? "beginner");
  const [aiProvider, setAiProvider] = useState<ProfileUpsertRequest["ai_provider"]>(props.initialProfile?.ai_provider ?? "auto");

  useEffect(() => {
    setDisplayName(props.initialProfile?.display_name ?? props.suggestedName);
    setProfileType(props.initialProfile?.profile_type ?? "child");
    setLevel(props.initialProfile?.level ?? "beginner");
    setAiProvider(props.initialProfile?.ai_provider ?? "auto");
  }, [props.initialProfile, props.suggestedName]);

  return (
    <section className="panel panel-profile">
      <p className="panel-eyebrow">Profile setup</p>
      <h1>Подберём ритм обучения под тебя.</h1>
      <p className="panel-copy">
        Это единственная настройка перед первым уроком. Потом LexiFox сам покажет
        урок дня и будет помнить твой прогресс.
      </p>

      <label className="field-label" htmlFor="display-name">
        Как тебя называть
      </label>
      <input
        id="display-name"
        className="text-input"
        maxLength={120}
        onChange={(event) => setDisplayName(event.target.value)}
        value={displayName}
      />

      <div className="choice-block">
        <p className="choice-label">Режим профиля</p>
        <div className="choice-grid">
          <ChoiceChip
            description="Больше самостоятельного тона и прямой обратной связи."
            isSelected={profileType === "adult"}
            label="Взрослый"
            onClick={() => setProfileType("adult")}
          />
          <ChoiceChip
            description="Мягкий тон, игровой ритм и более дружелюбные подсказки."
            isSelected={profileType === "child"}
            label="Ребёнок"
            onClick={() => setProfileType("child")}
          />
        </div>
      </div>

      <div className="choice-block">
        <p className="choice-label">Стартовый уровень</p>
        <div className="choice-grid">
          <ChoiceChip
            description="Первые базовые фразы и короткие конструкции."
            isSelected={level === "beginner"}
            label="Beginner"
            onClick={() => setLevel("beginner")}
          />
          <ChoiceChip
            description="Простые диалоги, школа, дом и ежедневные действия."
            isSelected={level === "elementary"}
            label="Elementary"
            onClick={() => setLevel("elementary")}
          />
          <ChoiceChip
            description="Более длинные ответы и устойчивые выражения."
            isSelected={level === "intermediate"}
            label="Intermediate"
            onClick={() => setLevel("intermediate")}
          />
        </div>
      </div>

      {props.errorMessage ? <p className="inline-error">{props.errorMessage}</p> : null}

      <div className="action-row">
        <button className="button button-ghost" onClick={props.onBack} type="button">
          Назад
        </button>
        <div className="choice-block">
          <p className="choice-label">AI provider</p>
          <div className="choice-grid">
            <ChoiceChip
              description="LexiFox сам выбирает доступный AI."
              isSelected={aiProvider === "auto"}
              label="Auto"
              onClick={() => setAiProvider("auto")}
            />
            <ChoiceChip
              description="Google Gemini для обратной связи и диалогов."
              isSelected={aiProvider === "gemini"}
              label="Gemini"
              onClick={() => setAiProvider("gemini")}
            />
            <ChoiceChip
              description="OpenRouter как альтернативный LLM-провайдер."
              isSelected={aiProvider === "openrouter"}
              label="OpenRouter"
              onClick={() => setAiProvider("openrouter")}
            />
            <ChoiceChip
              description="Z.AI / GLM для коротких ответов LexiFox."
              isSelected={aiProvider === "zai"}
              label="Z.AI"
              onClick={() => setAiProvider("zai")}
            />
          </div>
        </div>

        <button
          className="button button-primary"
          disabled={props.isSaving || displayName.trim().length === 0}
          onClick={() =>
            props.onSubmit({
              display_name: displayName.trim(),
              profile_type: profileType,
              level,
              ai_provider: aiProvider,
            })
          }
          type="button"
        >
          {props.isSaving ? "Сохраняем..." : props.initialProfile ? "Сохранить настройки" : "Начать обучение"}
        </button>
      </div>
    </section>
  );
}

function ChoiceChip(props: {
  description: string;
  isSelected: boolean;
  label: string;
  onClick: () => void;
}) {
  return (
    <button
      className={`choice-chip${props.isSelected ? " choice-chip-selected" : ""}`}
      onClick={props.onClick}
      type="button"
    >
      <strong>{props.label}</strong>
      <span>{props.description}</span>
    </button>
  );
}

function HomeCard(props: {
  errorMessage: string | null;
  homeSnapshot: HomeSnapshot | null;
  isRefreshing: boolean;
  notice: Notice | null;
  onOpenSettings: () => void;
  profile: ProfileResponse;
  sessionMode: SessionMode;
  onOpenLesson: () => void;
  onRefresh: () => void;
  onResetDevSession: () => void;
}) {
  const progress = props.homeSnapshot?.progress;
  const lesson = props.homeSnapshot?.lesson;
  const nextLevelGap = progress
    ? Math.max(progress.next_level_xp - progress.total_xp, 0)
    : null;
  const levelTrackPercent = progress
    ? Math.max(
        0,
        Math.min(
          100,
          (progress.level_progress_xp / Math.max(progress.next_level_xp, 1)) * 100,
        ),
      )
    : 0;

  return (
    <section className="panel panel-home">
      <div className="home-topline">
        <div>
          <p className="panel-eyebrow">Ready for today</p>
          <h1>{props.profile.display_name}, LexiFox уже собрал урок дня.</h1>
        </div>
        {props.sessionMode === "dev" ? (
          <button className="button button-ghost" onClick={props.onResetDevSession} type="button">
            Сбросить dev session
          </button>
        ) : null}
      </div>

      <div className="status-strip">
        <span>Level {props.profile.current_level_number}</span>
        <span>{props.profile.total_xp} XP</span>
        <span>Streak {props.profile.current_streak}</span>
        <span>AI: {props.profile.ai_provider}</span>
      </div>

      <div className="home-grid">
        <article className="spotlight-card">
          <p className="spotlight-label">Сегодняшняя цель</p>
          {progress ? (
            <>
              <ul className="goal-list">
                <li>
                  {progress.daily_goal.done_words}/{progress.daily_goal.target_words} слов
                </li>
                <li>
                  {progress.daily_goal.done_speaking}/{progress.daily_goal.target_speaking} speaking
                </li>
                <li>
                  {progress.daily_goal.done_dialogues}/{progress.daily_goal.target_dialogues} AI диалогов
                </li>
              </ul>
              <p className="goal-status">
                {progress.daily_goal_completed
                  ? "Отлично! Сегодняшняя цель уже выполнена."
                  : "Ещё немного, и цель дня будет закрыта."}
              </p>
            </>
          ) : (
            <p className="goal-status">Грузим цель дня...</p>
          )}
        </article>

        <article className="progress-card">
          <p className="spotlight-label">Рост уровня</p>
          {progress ? (
            <>
              <div className="level-row">
                <strong>Level {progress.level_number}</strong>
                <span>
                  {progress.total_xp} / {progress.next_level_xp} XP
                </span>
              </div>
              <div className="level-bar">
                <span style={{ width: `${levelTrackPercent}%` }} />
              </div>
              <p className="goal-status">
                До следующего уровня осталось {nextLevelGap} XP.
              </p>
            </>
          ) : (
            <p className="goal-status">Собираем прогресс...</p>
          )}
        </article>
      </div>

      <div className="lesson-card">
        <div>
          <p className="spotlight-label">Урок дня</p>
          <h2>{lesson?.title ?? "Подбираем lesson template..."}</h2>
          <p className="lesson-meta">
            {lesson
              ? `${lesson.topic} · ${lesson.activities.length} активностей`
              : "Как только lesson загрузится, здесь появится вход в lesson flow."}
          </p>
        </div>

        <div className="lesson-actions">
          <button
            className="button button-primary"
            disabled={!lesson || lesson.status === "completed"}
            onClick={props.onOpenLesson}
            type="button"
          >
            {lesson?.status === "completed" ? "Урок завершён" : "Открыть урок"}
          </button>
          <button className="button button-secondary" onClick={props.onRefresh} type="button">
            {props.isRefreshing ? "Обновляем..." : "Обновить сводку"}
          </button>
          <button className="button button-ghost" onClick={props.onOpenSettings} type="button">
            Настройки
          </button>
        </div>
      </div>

      {props.notice ? (
        <p className={`inline-notice inline-notice-${props.notice.tone}`}>{props.notice.text}</p>
      ) : null}

      {progress?.comparison_hint ? (
        <p className="comparison-note">{progress.comparison_hint}</p>
      ) : null}

      {progress?.recent_achievements.length ? (
        <div className="achievement-ribbon">
          {progress.recent_achievements.map((achievement) => (
            <span className="achievement-pill" key={achievement}>
              {achievement}
            </span>
          ))}
        </div>
      ) : null}

      {props.errorMessage ? <p className="inline-error">{props.errorMessage}</p> : null}
    </section>
  );
}

function LessonFlowCard(props: {
  lesson: TodayLessonResponse;
  onBack: () => void;
  onCompleted: (completedLesson: TodayLessonResponse) => void;
  userId: string;
}) {
  const [completedIds, setCompletedIds] = useState<Set<string>>(new Set());
  const [lessonError, setLessonError] = useState<string | null>(null);
  const [isAudioBusy, setIsAudioBusy] = useState<string | null>(null);
  const [ttsFallbackIds, setTtsFallbackIds] = useState<Set<string>>(new Set());
  const [recordingActivityId, setRecordingActivityId] = useState<string | null>(null);
  const [isUploadingSpeaking, setIsUploadingSpeaking] = useState(false);
  const [speakingFallbackIds, setSpeakingFallbackIds] = useState<Set<string>>(new Set());
  const [speakingResults, setSpeakingResults] = useState<Record<string, SpeakingCheckResponse>>({});
  const [dialogueSessionId, setDialogueSessionId] = useState<string | null>(null);
  const [dialogueMessages, setDialogueMessages] = useState<LessonChatMessage[]>([]);
  const [dialogueInput, setDialogueInput] = useState("");
  const [isDialogueBusy, setIsDialogueBusy] = useState(false);
  const [isDialogueDone, setIsDialogueDone] = useState(false);
  const [dialogueFallbackIds, setDialogueFallbackIds] = useState<Set<string>>(new Set());
  const [isCompletingLesson, setIsCompletingLesson] = useState(false);
  const mediaRecorderRef = useRef<MediaRecorder | null>(null);
  const mediaStreamRef = useRef<MediaStream | null>(null);
  const pendingSpeakingRef = useRef<{ activityId: string; expectedText: string } | null>(null);
  const audioObjectUrlRef = useRef<string | null>(null);

  const activities = useMemo<NormalizedLessonActivity[]>(
    () =>
      props.lesson.activities.map((activity, index) => ({
        ...activity,
        activity_id: activity.activity_id ?? `activity-${index}`,
      })),
    [props.lesson.activities],
  );

  const totalActivities = activities.length;
  const completedCount = activities.filter((activity) => completedIds.has(activity.activity_id)).length;
  const allActivitiesDone = totalActivities > 0 && completedCount === totalActivities;
  const fallbackActivityIds = useMemo(
    () => new Set([...ttsFallbackIds, ...speakingFallbackIds, ...dialogueFallbackIds]),
    [dialogueFallbackIds, speakingFallbackIds, ttsFallbackIds],
  );

  useEffect(() => {
    setCompletedIds(new Set());
    setLessonError(null);
    setIsAudioBusy(null);
    setTtsFallbackIds(new Set());
    setRecordingActivityId(null);
    setIsUploadingSpeaking(false);
    setSpeakingFallbackIds(new Set());
    setSpeakingResults({});
    setDialogueSessionId(null);
    setDialogueMessages([]);
    setDialogueInput("");
    setIsDialogueBusy(false);
    setIsDialogueDone(false);
    setDialogueFallbackIds(new Set());
    setIsCompletingLesson(false);
  }, [props.lesson.lesson_id]);

  useEffect(() => {
    return () => {
      if (mediaRecorderRef.current && mediaRecorderRef.current.state !== "inactive") {
        mediaRecorderRef.current.stop();
      }
      mediaStreamRef.current?.getTracks().forEach((track) => track.stop());
      if (audioObjectUrlRef.current) {
        URL.revokeObjectURL(audioObjectUrlRef.current);
      }
    };
  }, []);

  function markActivityCompleted(activityId: string) {
    setCompletedIds((current) => {
      const next = new Set(current);
      next.add(activityId);
      return next;
    });
  }

  function completeFallbackActivities() {
    if (fallbackActivityIds.size === 0) {
      return;
    }

    setCompletedIds((current) => {
      const next = new Set(current);
      for (const activityId of fallbackActivityIds) {
        next.add(activityId);
      }
      return next;
    });
    setLessonError(null);
  }

  function clearTtsFallback(activityId: string) {
    setTtsFallbackIds((current) => {
      if (!current.has(activityId)) {
        return current;
      }
      const next = new Set(current);
      next.delete(activityId);
      return next;
    });
  }

  function enableTtsFallback(activityId: string) {
    setTtsFallbackIds((current) => new Set(current).add(activityId));
  }

  function clearSpeakingFallback(activityId: string) {
    setSpeakingFallbackIds((current) => {
      if (!current.has(activityId)) {
        return current;
      }
      const next = new Set(current);
      next.delete(activityId);
      return next;
    });
  }

  function enableSpeakingFallback(activityId: string) {
    setSpeakingFallbackIds((current) => new Set(current).add(activityId));
  }

  function clearDialogueFallback(activityId: string) {
    setDialogueFallbackIds((current) => {
      if (!current.has(activityId)) {
        return current;
      }
      const next = new Set(current);
      next.delete(activityId);
      return next;
    });
  }

  function enableDialogueFallback(activityId: string) {
    setDialogueFallbackIds((current) => new Set(current).add(activityId));
  }

  async function playPromptAsSpeech(activityId: string, text: string) {
    if (!text.trim()) {
      return;
    }

    setLessonError(null);
    setIsAudioBusy(activityId);

    try {
      const audioBlob = await synthesizeSpeech(text);
      clearTtsFallback(activityId);
      if (audioObjectUrlRef.current) {
        URL.revokeObjectURL(audioObjectUrlRef.current);
      }

      const audioUrl = URL.createObjectURL(audioBlob);
      audioObjectUrlRef.current = audioUrl;
      const audio = new Audio(audioUrl);
      await audio.play();
      markActivityCompleted(activityId);
    } catch (error) {
      const message =
        error instanceof Error ? error.message : "Не удалось озвучить фразу.";
      enableTtsFallback(activityId);
      setLessonError("Голос LexiFox сейчас недоступен. Можно прочитать фразу текстом и продолжить.");
    } finally {
      setIsAudioBusy(null);
    }
  }

  async function beginSpeakingRecording(activityId: string, expectedText: string) {
    if (!expectedText.trim()) {
      setLessonError("Для speaking нужен expected text.");
      return;
    }

    if (!navigator.mediaDevices?.getUserMedia || !window.MediaRecorder) {
      setLessonError("В этом браузере недоступна запись микрофона.");
      return;
    }

    setLessonError(null);

    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      const recorder = new MediaRecorder(stream);
      const chunks: Blob[] = [];

      mediaStreamRef.current = stream;
      mediaRecorderRef.current = recorder;
      pendingSpeakingRef.current = { activityId, expectedText };

      recorder.ondataavailable = (event) => {
        if (event.data.size > 0) {
          chunks.push(event.data);
        }
      };

      recorder.onstop = async () => {
        const pendingSpeaking = pendingSpeakingRef.current;
        pendingSpeakingRef.current = null;
        mediaRecorderRef.current = null;
        mediaStreamRef.current?.getTracks().forEach((track) => track.stop());
        mediaStreamRef.current = null;
        setRecordingActivityId(null);

        if (!pendingSpeaking) {
          return;
        }

        setIsUploadingSpeaking(true);

        try {
          const audioBlob = new Blob(chunks, { type: "audio/webm" });
          const result = await speakingCheck(props.userId, {
            lessonId: props.lesson.lesson_id,
            expectedText: pendingSpeaking.expectedText,
            audioBlob,
          });
          clearSpeakingFallback(pendingSpeaking.activityId);
          setSpeakingResults((current) => ({
            ...current,
            [pendingSpeaking.activityId]: result,
          }));
          markActivityCompleted(pendingSpeaking.activityId);
        } catch (error) {
          const message =
            error instanceof Error ? error.message : "Не удалось проверить speaking.";
          enableSpeakingFallback(pendingSpeaking.activityId);
          setLessonError(
            "Проверка речи сейчас недоступна. Попробуй записать ответ ещё раз или продолжи без автооценки.",
          );
        } finally {
          setIsUploadingSpeaking(false);
        }
      };

      recorder.start();
      setRecordingActivityId(activityId);
    } catch (error) {
      const message =
        error instanceof Error ? error.message : "Не удалось получить доступ к микрофону.";
      setLessonError(message);
    }
  }

  function stopSpeakingRecording() {
    if (mediaRecorderRef.current && mediaRecorderRef.current.state !== "inactive") {
      mediaRecorderRef.current.stop();
    }
  }

  async function beginDialogue() {
    setLessonError(null);
    setIsDialogueBusy(true);

    try {
      const response = await startDialogue(
        props.userId,
        props.lesson.lesson_id,
        props.lesson.topic,
      );
      setDialogueSessionId(response.session_id);
      setDialogueMessages([
        {
          speaker: "ai",
          text: response.ai_reply,
        },
      ]);
      const dialogueActivity = activities.find((activity) => activity.type === "dialogue");
      if (dialogueActivity) {
        clearDialogueFallback(dialogueActivity.activity_id);
      }
      setIsDialogueDone(response.done);
    } catch (error) {
      const message =
        error instanceof Error ? error.message : "Не удалось запустить диалог.";
      const dialogueActivity = activities.find((activity) => activity.type === "dialogue");
      if (dialogueActivity) {
        enableDialogueFallback(dialogueActivity.activity_id);
      }
      setLessonError(
        "AI-диалог сейчас недоступен. Можно попробовать ещё раз или продолжить урок без него.",
      );
    } finally {
      setIsDialogueBusy(false);
    }
  }

  async function submitDialogueTurn(activityId: string) {
    if (!dialogueSessionId || !dialogueInput.trim()) {
      return;
    }

    setLessonError(null);
    setIsDialogueBusy(true);

    try {
      const response: DialogueTurnResponse = await sendDialogueTurn(
        props.userId,
        dialogueSessionId,
        dialogueInput.trim(),
      );
      setDialogueMessages((current) => [
        ...current,
        {
          speaker: "user",
          text: response.user_text,
        },
        {
          speaker: "ai",
          text: response.ai_reply,
          feedback: response.feedback,
        },
      ]);
      clearDialogueFallback(activityId);
      setDialogueInput("");
      setIsDialogueDone(response.done);
      if (response.done) {
        markActivityCompleted(activityId);
      }
    } catch (error) {
      const message =
        error instanceof Error ? error.message : "Не удалось отправить реплику.";
      enableDialogueFallback(activityId);
      setLessonError(
        "LexiFox не смог ответить в этом диалоге. Можно повторить отправку или завершить шаг вручную.",
      );
    } finally {
      setIsDialogueBusy(false);
    }
  }

  async function finishLesson() {
    setLessonError(null);
    setIsCompletingLesson(true);

    try {
      const completedLesson = await completeLesson(props.userId, props.lesson.lesson_id);
      await props.onCompleted(completedLesson);
    } catch (error) {
      const message =
        error instanceof Error ? error.message : "Не удалось завершить урок.";
      setLessonError(message);
    } finally {
      setIsCompletingLesson(false);
    }
  }

  return (
    <section className="panel panel-lesson">
      <div className="home-topline">
        <div>
          <p className="panel-eyebrow">Lesson flow</p>
          <h1>{props.lesson.title}</h1>
          <p className="panel-copy">
            Сначала слушаем, потом говорим, закрепляем слова и доводим короткий
            AI-диалог до конца.
          </p>
        </div>
        <button className="button button-ghost" onClick={props.onBack} type="button">
          Домой
        </button>
      </div>

      <div className="status-strip">
        <span>{props.lesson.topic}</span>
        <span>
          {completedCount}/{totalActivities} активностей
        </span>
        <span>Status: {props.lesson.status}</span>
      </div>

      <div className="lesson-stack">
        {activities.map((activity, index) => {
          const isCompleted = completedIds.has(activity.activity_id);
          const className = `activity-card${isCompleted ? " activity-card-completed" : ""}`;
          const hasTtsFallback = ttsFallbackIds.has(activity.activity_id);
          const hasSpeakingFallback = speakingFallbackIds.has(activity.activity_id);
          const hasDialogueFallback = dialogueFallbackIds.has(activity.activity_id);

          if (activity.type === "listening") {
            return (
              <article className={className} key={activity.activity_id}>
                <div className="activity-topline">
                  <span className="activity-index">{String(index + 1).padStart(2, "0")}</span>
                  <span className="activity-type">Listening</span>
                </div>
                <h2>{activity.prompt_text ?? "Listen to the phrase."}</h2>
                <p className="activity-copy">
                  Прослушай фразу. После успешного воспроизведения карточка засчитывается
                  автоматически.
                </p>
                <div className="action-row">
                  <button
                    className="button button-primary"
                    disabled={isAudioBusy === activity.activity_id}
                    onClick={() =>
                      void playPromptAsSpeech(activity.activity_id, activity.prompt_text ?? "")
                    }
                    type="button"
                  >
                    {isAudioBusy === activity.activity_id ? "Загружаем..." : "Прослушать"}
                  </button>
                  {isCompleted ? <span className="activity-done">Готово</span> : null}
                </div>
                {hasTtsFallback ? (
                  <div className="inline-notice inline-notice-neutral">
                    <p>Audio временно недоступно. Фраза для ручного продолжения:</p>
                    <strong>{activity.prompt_text ?? "Listen to the phrase."}</strong>
                    <div className="action-row activity-fallback-actions">
                      <button
                        className="button button-secondary"
                        onClick={() =>
                          void playPromptAsSpeech(activity.activity_id, activity.prompt_text ?? "")
                        }
                        type="button"
                      >
                        Повторить audio
                      </button>
                      <button
                        className="button button-ghost"
                        onClick={() => markActivityCompleted(activity.activity_id)}
                        type="button"
                      >
                        Продолжить по тексту
                      </button>
                    </div>
                  </div>
                ) : null}
              </article>
            );
          }

          if (activity.type === "speaking") {
            const speakingResult = speakingResults[activity.activity_id];
            const isRecording = recordingActivityId === activity.activity_id;

            return (
              <article className={className} key={activity.activity_id}>
                <div className="activity-topline">
                  <span className="activity-index">{String(index + 1).padStart(2, "0")}</span>
                  <span className="activity-type">Speaking</span>
                </div>
                <h2>{activity.prompt_text ?? "Say the sentence aloud."}</h2>
                <p className="activity-copy">
                  Сначала прослушай образец, потом запиши свой голос и отправь его на
                  проверку.
                </p>
                <div className="action-row">
                  <button
                    className="button button-secondary"
                    disabled={isAudioBusy === activity.activity_id}
                    onClick={() =>
                      void playPromptAsSpeech(
                        activity.activity_id,
                        activity.expected_answer ?? activity.prompt_text ?? "",
                      )
                    }
                    type="button"
                  >
                    {isAudioBusy === activity.activity_id ? "Готовим audio..." : "Образец"}
                  </button>
                  {!isRecording ? (
                    <button
                      className="button button-primary"
                      disabled={isUploadingSpeaking}
                      onClick={() =>
                        void beginSpeakingRecording(
                          activity.activity_id,
                          activity.expected_answer ?? "",
                        )
                      }
                      type="button"
                    >
                      {isUploadingSpeaking ? "Проверяем..." : "Записать голос"}
                    </button>
                  ) : (
                    <button className="button button-primary" onClick={stopSpeakingRecording} type="button">
                      Остановить и отправить
                    </button>
                  )}
                  {isCompleted ? <span className="activity-done">Speaking засчитан</span> : null}
                </div>
                {speakingResult ? (
                  <div className="feedback-box">
                    <strong>Score {speakingResult.score}</strong>
                    <p>LexiFox: {speakingResult.feedback}</p>
                    <p>Recognized: {speakingResult.recognized_text}</p>
                  </div>
                ) : null}
                {hasTtsFallback ? (
                  <div className="inline-notice inline-notice-neutral">
                    <p>Образец audio недоступен, но можно продолжить по тексту:</p>
                    <strong>{activity.expected_answer ?? activity.prompt_text ?? "Sample unavailable"}</strong>
                  </div>
                ) : null}
                {hasSpeakingFallback ? (
                  <div className="inline-notice inline-notice-neutral">
                    <p>Auto-check сейчас не сработал. Следующий шаг можно выбрать вручную.</p>
                    <div className="action-row activity-fallback-actions">
                      <button
                        className="button button-secondary"
                        onClick={() =>
                          void beginSpeakingRecording(
                            activity.activity_id,
                            activity.expected_answer ?? "",
                          )
                        }
                        type="button"
                      >
                        Записать ещё раз
                      </button>
                      <button
                        className="button button-ghost"
                        onClick={() => {
                          clearSpeakingFallback(activity.activity_id);
                          markActivityCompleted(activity.activity_id);
                        }}
                        type="button"
                      >
                        Продолжить без автооценки
                      </button>
                    </div>
                  </div>
                ) : null}
              </article>
            );
          }

          if (activity.type === "vocabulary") {
            return (
              <article className={className} key={activity.activity_id}>
                <div className="activity-topline">
                  <span className="activity-index">{String(index + 1).padStart(2, "0")}</span>
                  <span className="activity-type">Vocabulary</span>
                </div>
                <h2>{activity.word ?? "Word card"}</h2>
                <p className="activity-copy">
                  Перевод: {activity.translation ?? "translation missing"}.
                </p>
                <div className="action-row">
                  <button
                    className="button button-primary"
                    disabled={isCompleted}
                    onClick={() => markActivityCompleted(activity.activity_id)}
                    type="button"
                  >
                    {isCompleted ? "Слово сохранено" : "Я запомнил"}
                  </button>
                </div>
              </article>
            );
          }

          if (activity.type === "dialogue") {
            return (
              <article className={className} key={activity.activity_id}>
                <div className="activity-topline">
                  <span className="activity-index">{String(index + 1).padStart(2, "0")}</span>
                  <span className="activity-type">AI dialogue</span>
                </div>
                <h2>{activity.prompt_text ?? "Talk with LexiFox."}</h2>
                <p className="activity-copy">
                  Сделай три короткие реплики. После этого диалог будет закрыт и пойдёт в
                  прогресс дня.
                </p>
                {!dialogueSessionId ? (
                  <div className="action-row">
                    <button
                      className="button button-primary"
                      disabled={isDialogueBusy}
                      onClick={() => void beginDialogue()}
                      type="button"
                    >
                      {isDialogueBusy ? "Запускаем..." : "Начать диалог"}
                    </button>
                  </div>
                ) : (
                  <>
                    <div className="dialogue-thread">
                      {dialogueMessages.map((message, messageIndex) => (
                        <div
                          className={`dialogue-bubble dialogue-bubble-${message.speaker}`}
                          key={`${message.speaker}-${messageIndex}`}
                        >
                          <strong>{message.speaker === "ai" ? "LexiFox" : "You"}</strong>
                          <p>{message.text}</p>
                          {message.feedback ? <span>{message.feedback}</span> : null}
                        </div>
                      ))}
                    </div>

                    <div className="dialogue-compose">
                      <input
                        className="text-input"
                        disabled={isDialogueBusy || isDialogueDone}
                        onChange={(event) => setDialogueInput(event.target.value)}
                        placeholder="Type your next sentence in English"
                        value={dialogueInput}
                      />
                      <button
                        className="button button-primary"
                        disabled={isDialogueBusy || isDialogueDone || dialogueInput.trim().length === 0}
                        onClick={() => void submitDialogueTurn(activity.activity_id)}
                        type="button"
                      >
                        {isDialogueBusy ? "Отправляем..." : "Отправить"}
                      </button>
                    </div>

                    {isDialogueDone ? <span className="activity-done">Диалог завершён</span> : null}
                  </>
                )}
              </article>
            );
          }

          return (
            <article className={className} key={activity.activity_id}>
              <div className="activity-topline">
                <span className="activity-index">{String(index + 1).padStart(2, "0")}</span>
                <span className="activity-type">Activity</span>
              </div>
              <h2>{activity.prompt_text ?? "Unknown activity"}</h2>
            </article>
          );
        })}
      </div>

      {lessonError ? <p className="inline-error">{lessonError}</p> : null}
      {fallbackActivityIds.size > 0 ? (
        <div className="inline-notice inline-notice-neutral">
          <p>
            Один из voice или AI шагов временно недоступен. Урок можно не прерывать: продолжай вручную
            и вернись к полной проверке позже.
          </p>
          <div className="action-row activity-fallback-actions">
            <button
              className="button button-secondary"
              onClick={completeFallbackActivities}
              type="button"
            >
              Продолжить без недоступных шагов
            </button>
          </div>
        </div>
      ) : null}

      <div className="action-row">
        <button className="button button-ghost" onClick={props.onBack} type="button">
          Вернуться назад
        </button>
        <button
          className="button button-primary"
          disabled={!allActivitiesDone || isCompletingLesson}
          onClick={() => void finishLesson()}
          type="button"
        >
          {isCompletingLesson ? "Завершаем..." : "Завершить урок"}
        </button>
      </div>
    </section>
  );
}

function LessonSummaryCard(props: {
  summary: LessonSummary;
  onContinue: () => void;
}) {
  const { lesson, progress, xpGained, previousLevelNumber } = props.summary;
  const nextLevelGap = Math.max(progress.next_level_xp - progress.total_xp, 0);
  const levelTrackPercent = Math.max(
    0,
    Math.min(
      100,
      (progress.level_progress_xp / Math.max(progress.next_level_xp, 1)) * 100,
    ),
  );
  const didLevelUp = progress.level_number > previousLevelNumber;
  const learnedWords = lesson.target_words
    .map((item) => item.word)
    .filter((item): item is string => Boolean(item));

  return (
    <section className="panel panel-summary">
      <p className="panel-eyebrow">Lesson complete</p>
      <h1>ЛексиФокс довёл урок до конца.</h1>
      <p className="panel-copy">
        Отличная работа. Теперь рост видно сразу: XP, streak, уровень и достижения уже
        обновлены.
      </p>

      <div className="summary-hero">
        <div className="summary-xp">+{xpGained} XP</div>
        <div>
          <strong>Level {progress.level_number}</strong>
          <p className="goal-status">
            До следующего уровня осталось {nextLevelGap} XP.
          </p>
        </div>
      </div>

      {didLevelUp ? (
        <div className="summary-banner">Level Up! Теперь ты на уровне {progress.level_number}.</div>
      ) : null}

      <div className="home-grid summary-grid">
        <article className="spotlight-card">
          <p className="spotlight-label">Рост</p>
          <div className="level-row">
            <strong>{progress.total_xp} XP</strong>
            <span>Streak {progress.current_streak}</span>
          </div>
          <div className="level-bar">
            <span style={{ width: `${levelTrackPercent}%` }} />
          </div>
          <p className="goal-status">
            Прогресс внутри уровня: {progress.level_progress_xp} XP.
          </p>
        </article>

        <article className="spotlight-card">
          <p className="spotlight-label">Цель дня</p>
          <ul className="goal-list">
            <li>
              {progress.daily_goal.done_words}/{progress.daily_goal.target_words} слов
            </li>
            <li>
              {progress.daily_goal.done_speaking}/{progress.daily_goal.target_speaking} speaking
            </li>
            <li>
              {progress.daily_goal.done_dialogues}/{progress.daily_goal.target_dialogues} AI диалогов
            </li>
          </ul>
          <p className="goal-status">
            {progress.daily_goal_completed
              ? "Сегодняшняя цель закрыта."
              : "Цель дня ещё не завершена, но прогресс уже сохранён."}
          </p>
        </article>
      </div>

      <div className="summary-block">
        <p className="spotlight-label">Новые слова</p>
        <div className="achievement-ribbon">
          {learnedWords.length ? (
            learnedWords.map((word) => (
              <span className="achievement-pill" key={word}>
                {word}
              </span>
            ))
          ) : (
            <span className="achievement-pill">lesson vocabulary saved</span>
          )}
        </div>
      </div>

      <div className="summary-block">
        <p className="spotlight-label">Achievements</p>
        <div className="achievement-ribbon">
          {progress.recent_achievements.length ? (
            progress.recent_achievements.map((achievement) => (
              <span className="achievement-pill" key={achievement}>
                {achievement}
              </span>
            ))
          ) : (
            <span className="achievement-pill">Новых достижений пока нет</span>
          )}
        </div>
      </div>

      <div className="summary-quote">
        LexiFox: "Отличная работа. Сегодня ты стал ещё сильнее в английском."
      </div>

      <div className="action-row">
        <button className="button button-primary" onClick={props.onContinue} type="button">
          На главный экран
        </button>
      </div>
    </section>
  );
}

function ErrorCard(props: {
  errorMessage: string | null;
  onRetry: () => void;
}) {
  return (
    <section className="panel panel-error">
      <p className="panel-eyebrow">Something went wrong</p>
      <h1>LexiFox споткнулся, но мы быстро вернёмся.</h1>
      <p className="panel-copy">
        {props.errorMessage ?? "Произошла ошибка при запуске приложения."}
      </p>
      <div className="action-row">
        <button className="button button-primary" onClick={props.onRetry} type="button">
          Попробовать снова
        </button>
      </div>
    </section>
  );
}
