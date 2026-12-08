import type { Metadata } from "next";
import "./globals.css";
import { AppNav } from "@/components/AppNav";

export const metadata: Metadata = {
  title: "Scy Mikhuy · Alimentación que acompaña",
  description: "Planificación alimentaria personalizada para acompañar el crecimiento.",
};

export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  return <html lang="es"><body><div className="shell"><AppNav />{children}<footer className="footer">Scy Mikhuy · ideas de alimentación para acompañar cada día</footer></div></body></html>;
}
