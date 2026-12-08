export const API_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

export type QuestionnairePayload = {
  eating_habits: Record<string, unknown>;
  preferred_foods: string[];
  child_name: string;
  child_age: number;
  child_weight_kg: number;
  child_height_cm: number;
  sex_for_equation: "female" | "male";
  activity_level: "sedentary" | "light" | "moderate" | "high" | "very_high";
  consent_accepted: true;
};

export type Dish = {
  id: string;
  name: string;
  portion: number;
  portion_label: string;
  kcal: number;
  ingredients: { name: string; portion: string }[];
};

async function readError(response: Response): Promise<Error> {
  try {
    const data = await response.json() as { detail?: string };
    return new Error(data.detail ?? "Ocurrió un error. Inténtalo de nuevo.");
  } catch {
    return new Error("No se pudo conectar con el servicio. Revisa que la API esté disponible.");
  }
}

export async function submitQuestionnaire(payload: QuestionnairePayload) {
  const response = await fetch(`${API_URL}/api/questionnaire`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  if (!response.ok) throw await readError(response);
  return response.json() as Promise<{ session_id: string; kcal_target: number; kcal_target_is_estimate: true; created_at: string }>;
}

export async function fetchMenus(filter: string, ingredient: string, sessionId: string | null) {
  const params = new URLSearchParams({ filter, limit: "30" });
  if (ingredient.trim()) params.set("ingredient", ingredient.trim());
  if (sessionId) params.set("session_id", sessionId);
  const response = await fetch(`${API_URL}/api/menus?${params.toString()}`, { cache: "no-store" });
  if (!response.ok) throw await readError(response);
  return response.json() as Promise<{ items: Dish[]; total: number }>;
}

export async function fetchCalendar(sessionId: string) {
  const response = await fetch(`${API_URL}/api/calendar?session_id=${encodeURIComponent(sessionId)}`, { cache: "no-store" });
  if (!response.ok) throw await readError(response);
  return response.json() as Promise<{ session_id: string; meals: never[] }>;
}

export async function sendImage(file: File) {
  const body = new FormData();
  body.append("image", file);
  const response = await fetch(`${API_URL}/api/analyze-image`, { method: "POST", body });
  if (!response.ok) throw await readError(response);
  return response.json() as Promise<{ simulated: true; suggested_dish: string; message: string }>;
}
