"use client";

import { FormEvent, useState } from "react";
import { useRouter } from "next/navigation";
import { submitQuestionnaire, type QuestionnairePayload } from "@/lib/api";
import { setSessionId } from "@/lib/session";

export default function OnboardingPage() {
  const router = useRouter();
  const [consent, setConsent] = useState(false);
  const [preferredFoods, setPreferredFoods] = useState("");
  const [habits, setHabits] = useState("");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError("");
    if (!consent) {
      setError("Necesitamos tu consentimiento para guardar el perfil y continuar.");
      return;
    }
    const form = new FormData(event.currentTarget);
    const payload: QuestionnairePayload = {
      eating_habits: { notes: habits.split(",").map((item) => item.trim()).filter(Boolean) },
      preferred_foods: preferredFoods.split(",").map((item) => item.trim()).filter(Boolean),
      child_name: String(form.get("child_name") ?? "").trim(),
      child_age: Number(form.get("child_age")),
      child_weight_kg: Number(form.get("child_weight_kg")),
      child_height_cm: Number(form.get("child_height_cm")),
      sex_for_equation: String(form.get("sex_for_equation")) as "female" | "male",
      activity_level: String(form.get("activity_level")) as QuestionnairePayload["activity_level"],
      consent_accepted: true,
    };
    setBusy(true);
    try {
      const result = await submitQuestionnaire(payload);
      setSessionId(result.session_id);
      router.push("/dashboard");
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : "No se pudo guardar el perfil.");
    } finally {
      setBusy(false);
    }
  }

  return <main>
    <section className="hero"><div className="eyebrow">Un comienzo sencillo · 01 / 04</div><h1>Comer bien también<br />puede sentirse fácil.</h1><p>Cuéntanos un poco sobre tu peque. Usaremos sus preferencias para acercarte a ideas de comida cotidianas, con ingredientes que conoces.</p></section>
    <section className="panel" aria-labelledby="form-title"><div style={{display:"flex",justifyContent:"space-between",gap:20,alignItems:"start",marginBottom:22}}><div><div className="eyebrow">Perfil familiar</div><h2 id="form-title" style={{fontFamily:"Fraunces,serif",fontWeight:500,margin:"7px 0 4px"}}>Empecemos por conocernos</h2><div className="hint">Los campos con * son necesarios para preparar tu perfil.</div></div><span className="chip">2–3 minutos</span></div>
      <form className="form-grid" onSubmit={handleSubmit}>
        <div className="field"><label htmlFor="child_name">¿Cómo le llamamos? *</label><input id="child_name" name="child_name" required maxLength={100} autoComplete="off" placeholder="Por ejemplo, Sam" /></div>
        <div className="field"><label htmlFor="child_age">Edad en años *</label><input id="child_age" name="child_age" type="number" required min={1} max={18} placeholder="8" /></div>
        <div className="field"><label htmlFor="child_weight_kg">Peso (kg) *</label><input id="child_weight_kg" name="child_weight_kg" type="number" required min={5} max={200} step="0.1" placeholder="28" /></div>
        <div className="field"><label htmlFor="child_height_cm">Estatura (cm) *</label><input id="child_height_cm" name="child_height_cm" type="number" required min={40} max={230} step="0.1" placeholder="128" /></div>
        <div className="field"><label htmlFor="sex_for_equation">Dato requerido por la fórmula *</label><select id="sex_for_equation" name="sex_for_equation" required defaultValue=""><option value="" disabled>Selecciona una opción</option><option value="female">Femenino</option><option value="male">Masculino</option></select><span className="hint">Se solicita únicamente para elegir el coeficiente de una estimación general.</span></div>
        <div className="field"><label htmlFor="activity_level">Actividad habitual *</label><select id="activity_level" name="activity_level" required defaultValue="moderate"><option value="sedentary">Principalmente en reposo</option><option value="light">Ligera</option><option value="moderate">Moderada</option><option value="high">Alta</option><option value="very_high">Muy alta</option></select></div>
        <div className="field full"><label htmlFor="preferred_foods">Alimentos que disfruta</label><input id="preferred_foods" value={preferredFoods} onChange={(event) => setPreferredFoods(event.target.value)} placeholder="Quinua, tomate, pollo…" /><span className="hint">Sepáralos con comas; puedes editar esta lista después.</span></div>
        <div className="field full"><label htmlFor="habits">Hábitos o detalles que quieras compartir</label><textarea id="habits" rows={3} value={habits} onChange={(event) => setHabits(event.target.value)} placeholder="Horarios, alimentos que evita, gustos de la familia…" /></div>
        <div className="field full"><label className="check-row"><input type="checkbox" checked={consent} onChange={(event) => setConsent(event.target.checked)} required /><span><strong>Acepto el uso de estos datos para esta aplicación.</strong><br />Entiendo que la información se usará para este perfil y para mostrar ideas de menú. El objetivo calórico es solo una estimación informativa y no es consejo médico.</span></label></div>
        {error && <div className="field full"><div role="alert" className="error">{error}</div></div>}
        <div className="field full" style={{display:"flex",alignItems:"center",justifyContent:"space-between",flexDirection:"row",gap:16}}><span className="hint">Tu perfil no requiere crear una cuenta.</span><button className="btn" type="submit" disabled={busy || !consent}>{busy ? "Guardando…" : "Crear mi perfil →"}</button></div>
      </form>
    </section>
    <div className="alert-note" style={{marginTop:18}}>Esta aplicación es una demostración. Las necesidades nutricionales de cada niño son distintas; consulta con un profesional antes de hacer cambios importantes.</div>
  </main>;
}
