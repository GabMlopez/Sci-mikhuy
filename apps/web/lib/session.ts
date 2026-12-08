const SESSION_KEY = "scy-mikhuy-session";

export function getSessionId(): string | null {
  if (typeof window === "undefined") return null;
  return window.localStorage.getItem(SESSION_KEY);
}

export function setSessionId(sessionId: string): void {
  window.localStorage.setItem(SESSION_KEY, sessionId);
}

export function clearSessionId(): void {
  window.localStorage.removeItem(SESSION_KEY);
}
