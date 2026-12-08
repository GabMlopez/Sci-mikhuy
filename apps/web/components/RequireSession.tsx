"use client";

import { ReactNode, useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { getSessionId } from "@/lib/session";

export function RequireSession({ children }: { children: ReactNode }) {
  const router = useRouter();
  const [allowed, setAllowed] = useState(false);

  useEffect(() => {
    if (getSessionId()) setAllowed(true);
    else router.replace("/onboarding");
  }, [router]);

  if (!allowed) return <main><section className="hero"><div className="eyebrow">Perfil requerido</div><h1>Un momento…</h1><p>Te llevamos al inicio para completar tu perfil y consentimiento.</p></section></main>;
  return children;
}
