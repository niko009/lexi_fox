export interface TelegramWebAppUser {
  first_name?: string;
  username?: string;
}

export interface TelegramWebApp {
  initData: string;
  ready(): void;
  expand(): void;
  initDataUnsafe?: {
    user?: TelegramWebAppUser;
  };
}

declare global {
  interface Window {
    Telegram?: {
      WebApp?: TelegramWebApp;
    };
  }

  interface ImportMetaEnv {
    readonly VITE_API_BASE_URL?: string;
    readonly VITE_TELEGRAM_INIT_DATA?: string;
    readonly VITE_DEV_USER_ID?: string;
  }
}

const DEV_USER_ID_STORAGE_KEY = "lexifox.dev-user-id";
const SESSION_TOKEN_STORAGE_KEY = "lexifox.session-token";

export function getTelegramWebApp(): TelegramWebApp | null {
  return window.Telegram?.WebApp ?? null;
}

export function prepareTelegramWebApp(): void {
  const webApp = getTelegramWebApp();
  webApp?.ready();
  webApp?.expand();
}

export function getAvailableInitData(): string | null {
  const telegramInitData = getTelegramWebApp()?.initData?.trim();
  if (telegramInitData) {
    return telegramInitData;
  }

  const envInitData = import.meta.env.VITE_TELEGRAM_INIT_DATA?.trim();
  return envInitData || null;
}

export function getSuggestedDisplayName(): string {
  const telegramUser = getTelegramWebApp()?.initDataUnsafe?.user;
  return (
    telegramUser?.first_name?.trim() ||
    telegramUser?.username?.trim() ||
    "Learner"
  );
}

export function getStoredDevUserId(): string | null {
  const envUserId = import.meta.env.VITE_DEV_USER_ID?.trim();
  if (envUserId) {
    return envUserId;
  }

  return window.localStorage.getItem(DEV_USER_ID_STORAGE_KEY);
}

export function storeDevUserId(userId: string): void {
  window.localStorage.setItem(DEV_USER_ID_STORAGE_KEY, userId);
}

export function getStoredSessionToken(): string | null {
  return window.localStorage.getItem(SESSION_TOKEN_STORAGE_KEY);
}

export function storeSessionToken(sessionToken: string): void {
  window.localStorage.setItem(SESSION_TOKEN_STORAGE_KEY, sessionToken);
}

export function clearStoredSessionToken(): void {
  window.localStorage.removeItem(SESSION_TOKEN_STORAGE_KEY);
}

export function clearStoredDevUserId(): void {
  window.localStorage.removeItem(DEV_USER_ID_STORAGE_KEY);
}
