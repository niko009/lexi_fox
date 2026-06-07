export interface TelegramAuthResponse {
  user_id: string;
  profile_exists: boolean;
  session_token: string;
}

export interface ProfileResponse {
  id: string;
  user_id: string;
  profile_type: "adult" | "child";
  display_name: string;
  level: "beginner" | "elementary" | "intermediate";
  ui_language: string;
  ai_provider: "auto" | "gemini" | "openrouter" | "zai";
  current_streak: number;
  total_xp: number;
  current_level_number: number;
  level_progress_xp: number;
  next_level_xp: number;
  last_lesson_date: string | null;
}

export interface ProfileUpsertRequest {
  profile_type: "adult" | "child";
  display_name: string;
  level: "beginner" | "elementary" | "intermediate";
  ai_provider: "auto" | "gemini" | "openrouter" | "zai";
}

export interface DailyGoalSnapshot {
  target_words: number;
  done_words: number;
  target_speaking: number;
  done_speaking: number;
  target_dialogues: number;
  done_dialogues: number;
  completed: boolean;
}

export interface ProgressSummaryResponse {
  level: string;
  level_number: number;
  level_progress_xp: number;
  next_level_xp: number;
  current_streak: number;
  total_xp: number;
  learned_words: number;
  problem_words: number;
  daily_goal_completed: boolean;
  daily_goal: DailyGoalSnapshot;
  comparison_hint: string | null;
  recent_achievements: string[];
}

export interface TodayLessonResponse {
  lesson_id: string;
  lesson_date: string;
  title: string;
  level: string;
  status: "new" | "in_progress" | "completed";
  template_id: string;
  topic: string;
  target_words: Array<{ word?: string; translation?: string }>;
  review_words: string[];
  activities: Array<{
    activity_id?: string;
    type?: string;
    prompt_text?: string;
    expected_answer?: string;
    word?: string;
    translation?: string;
  }>;
}

export interface SpeakingCheckResponse {
  recognized_text: string;
  score: number;
  feedback: string;
  error_tags: string[];
}

export interface DialogueStartResponse {
  session_id: string;
  ai_reply: string;
  done: boolean;
}

export interface DialogueTurnResponse {
  user_text: string;
  feedback: string;
  ai_reply: string;
  done: boolean;
}

const API_BASE_URL = (import.meta.env.VITE_API_BASE_URL ?? "/api").replace(/\/$/, "");

function buildAuthHeaders(userId?: string): HeadersInit {
  const headers: Record<string, string> = {};
  const sessionToken = window.localStorage.getItem("lexifox.session-token");
  if (sessionToken) {
    headers["X-Session-Token"] = sessionToken;
  }
  if (userId) {
    headers["X-User-Id"] = userId;
  }
  return headers;
}

async function requestJson<T>(
  path: string,
  options: RequestInit = {},
): Promise<T> {
  const response = await fetch(`${API_BASE_URL}${path}`, {
    ...options,
    headers: {
      "Content-Type": "application/json",
      ...(options.headers ?? {}),
    },
  });

  if (!response.ok) {
    const errorText = await response.text();
    throw new Error(errorText || `Request failed with status ${response.status}`);
  }

  return (await response.json()) as T;
}

async function requestBlob(
  path: string,
  options: RequestInit = {},
): Promise<Blob> {
  const response = await fetch(`${API_BASE_URL}${path}`, options);

  if (!response.ok) {
    const errorText = await response.text();
    throw new Error(errorText || `Request failed with status ${response.status}`);
  }

  return response.blob();
}

export function authenticateWithTelegram(
  initData: string,
): Promise<TelegramAuthResponse> {
  return requestJson<TelegramAuthResponse>("/auth/telegram", {
    method: "POST",
    body: JSON.stringify({ init_data: initData }),
  });
}

export async function getProfile(userId: string): Promise<ProfileResponse | null> {
  const response = await fetch(`${API_BASE_URL}/profile`, {
    headers: {
      ...buildAuthHeaders(userId),
    },
  });

  if (response.status === 404) {
    return null;
  }

  if (!response.ok) {
    const errorText = await response.text();
    throw new Error(errorText || `Request failed with status ${response.status}`);
  }

  return (await response.json()) as ProfileResponse;
}

export function upsertProfile(
  userId: string,
  payload: ProfileUpsertRequest,
): Promise<ProfileResponse> {
  return requestJson<ProfileResponse>("/profile", {
    method: "POST",
    headers: {
      ...buildAuthHeaders(userId),
    },
    body: JSON.stringify(payload),
  });
}

export function getProgress(userId: string): Promise<ProgressSummaryResponse> {
  return requestJson<ProgressSummaryResponse>("/progress", {
    headers: {
      ...buildAuthHeaders(userId),
    },
  });
}

export function getTodayLesson(userId: string): Promise<TodayLessonResponse> {
  return requestJson<TodayLessonResponse>("/lessons/today", {
    headers: {
      ...buildAuthHeaders(userId),
    },
  });
}

export function synthesizeSpeech(
  text: string,
  voice?: string,
): Promise<Blob> {
  return requestBlob("/speech/tts", {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify({ text, voice }),
  });
}

export async function speakingCheck(
  userId: string,
  payload: {
    lessonId: string;
    expectedText: string;
    audioBlob: Blob;
    filename?: string;
  },
): Promise<SpeakingCheckResponse> {
  const formData = new FormData();
  formData.append("lesson_id", payload.lessonId);
  formData.append("expected_text", payload.expectedText);
  formData.append("file", payload.audioBlob, payload.filename ?? "speech.webm");

  const response = await fetch(`${API_BASE_URL}/speaking/check`, {
    method: "POST",
    headers: {
      ...buildAuthHeaders(userId),
    },
    body: formData,
  });

  if (!response.ok) {
    const errorText = await response.text();
    throw new Error(errorText || `Request failed with status ${response.status}`);
  }

  return (await response.json()) as SpeakingCheckResponse;
}

export function startDialogue(
  userId: string,
  lessonId: string,
  topic: string,
): Promise<DialogueStartResponse> {
  return requestJson<DialogueStartResponse>("/dialogue/start", {
    method: "POST",
    headers: {
      ...buildAuthHeaders(userId),
    },
    body: JSON.stringify({
      lesson_id: lessonId,
      topic,
    }),
  });
}

export function sendDialogueTurn(
  userId: string,
  sessionId: string,
  userText: string,
): Promise<DialogueTurnResponse> {
  return requestJson<DialogueTurnResponse>(`/dialogue/${sessionId}/turn`, {
    method: "POST",
    headers: {
      ...buildAuthHeaders(userId),
    },
    body: JSON.stringify({
      user_text: userText,
    }),
  });
}

export function completeLesson(
  userId: string,
  lessonId: string,
): Promise<TodayLessonResponse> {
  return requestJson<TodayLessonResponse>(`/lessons/${lessonId}/complete`, {
    method: "POST",
    headers: {
      ...buildAuthHeaders(userId),
    },
  });
}
