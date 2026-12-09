"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";

const links = [
  ["Inicio", "/onboarding"],
  ["Calendario", "/dashboard"],
  ["Menús", "/menus"],
  ["Analizar", "/analyze"],
] as const;

export function AppNav() {
  const pathname = usePathname();
  return <header className="topbar"><Link className="brand" href="/onboarding" aria-label="Ir al inicio">scy<span>·</span>mikhuy</Link><nav className="nav" aria-label="Navegación principal">{links.map(([label, href]) => <Link className={pathname === href ? "active" : ""} href={href} key={href} aria-current={pathname === href ? "page" : undefined}>{label}</Link>)}</nav></header>;
}
