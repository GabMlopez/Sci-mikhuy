"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { CalendarScaffold } from "@/components/CalendarScaffold";
import { RequireSession } from "@/components/RequireSession";
import { fetchCalendar } from "@/lib/api";
import { getSessionId } from "@/lib/session";

export default function DashboardPage() {
  const [sessionId, setCurrentSession] = useState<string | null>(null);
  const [calendarError, setCalendarError] = useState("");

  useEffect(() => {
    const activeSession = getSessionId();
    setCurrentSession(activeSession);
    if (activeSession) {
      void fetchCalendar(activeSession).catch((reason: unknown) => setCalendarError(reason instanceof Error ? reason.message : "No se pudo consultar el calendario."));
    }
  }, []);

  return <RequireSession><main><section className="hero"><div className="eyebrow">Un espacio para planificar · 02 / 04</div><h1>Hola, qué bueno verte.</h1><p>Tu calendario es un lienzo abierto. Empieza con una idea de menú y ve armando, poco a poco, una rutina que funcione para tu familia.</p></section>
    <section className="grid two" style={{marginBottom:20}}><article className="panel kcal-card"><div className="eyebrow">Tu perfil</div><h2 style={{fontFamily:"Fraunces,serif",fontWeight:500,fontSize:27,margin:"8px 0"}}>{sessionId ? "Perfil familiar activo" : "Tu perfil te espera"}</h2><p style={{color:"#d5e3d9",fontSize:13,lineHeight:1.6}}>{sessionId ? "Tu sesión anónima está lista para descubrir ideas de menú." : "Completa el breve cuestionario para guardar tus preferencias."}</p><div className="hint" style={{color:"#d5e3d9"}}>Estimación calórica no mostrada en este resumen para minimizar datos del perfil.</div>{!sessionId && <Link className="btn" style={{marginTop:17,background:"var(--lime)",color:"var(--green-dark)"}} href="/onboarding">Completar perfil →</Link>}</article><article className="panel" style={{background:"#f0f3e9"}}><div className="eyebrow">Un buen comienzo</div><h2 style={{fontFamily:"Fraunces,serif",fontWeight:500,fontSize:27,margin:"8px 0"}}>Una idea a la vez.</h2><p className="hint" style={{fontSize:14}}>Encuentra platos con ingredientes que ya disfrutas y usa el calendario para imaginar tu semana.</p><Link className="btn secondary" style={{marginTop:14}} href="/menus">Explorar menús →</Link></article></section>
    {calendarError && <div className="error" role="alert" style={{marginBottom:16}}>{calendarError}</div>}<CalendarScaffold/>
  </main></RequireSession>;
}
