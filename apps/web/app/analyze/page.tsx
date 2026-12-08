"use client";

import { ChangeEvent, useEffect, useState } from "react";
import Image from "next/image";
import { RequireSession } from "@/components/RequireSession";
import { sendImage } from "@/lib/api";

type Analysis = { simulated: true; suggested_dish: string; message: string };

export default function AnalyzePage() {
  const [file, setFile] = useState<File | null>(null);
  const [preview, setPreview] = useState("");
  const [result, setResult] = useState<Analysis | null>(null);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  useEffect(() => () => { if (preview) URL.revokeObjectURL(preview); }, [preview]);

  function chooseFile(event: ChangeEvent<HTMLInputElement>) {
    const picked = event.target.files?.[0] ?? null;
    setFile(picked);
    setResult(null);
    setError("");
    setPreview((current) => { if (current) URL.revokeObjectURL(current); return picked ? URL.createObjectURL(picked) : ""; });
  }

  async function analyze() {
    if (!file) { setError("Elige una imagen para continuar."); return; }
    setBusy(true); setError(""); setResult(null);
    try { setResult(await sendImage(file)); }
    catch (reason) { setError(reason instanceof Error ? reason.message : "No se pudo analizar la imagen."); }
    finally { setBusy(false); }
  }

  return <RequireSession><main><section className="hero"><div className="eyebrow">Una prueba visual · 04 / 04</div><h1>Una foto, una idea.</h1><p>Prueba la experiencia de cargar un plato. Esta demostración no identifica alimentos reales; solo muestra cómo se sentirá el flujo cuando el análisis esté disponible.</p></section>
    <section className="grid two"><div className="panel"><div className="eyebrow">Carga de imagen</div><h2 style={{fontFamily:"Fraunces,serif",fontWeight:500,margin:"8px 0 18px"}}>Muéstranos tu plato</h2><label className="upload" htmlFor="image-file">{preview ? <Image src={preview} alt="Vista previa de la imagen seleccionada" width={640} height={440} unoptimized style={{maxWidth:"100%",maxHeight:220,width:"auto",height:"auto",objectFit:"contain",borderRadius:12}}/> : <div><div style={{fontSize:32,marginBottom:8}}>✳</div><strong>Elige una foto o toma una ahora</strong><p className="hint">JPEG, PNG, WEBP o GIF · Máximo 8 MB</p></div>}<input id="image-file" type="file" accept="image/jpeg,image/png,image/webp,image/gif" capture="environment" onChange={chooseFile}/></label>{file && <p className="hint">{file.name} · {(file.size/1024/1024).toFixed(1)} MB</p>}<button className="btn" style={{marginTop:12,width:"100%"}} onClick={() => void analyze()} disabled={busy || !file}>{busy ? "Preparando respuesta…" : "Mostrar análisis de prueba →"}</button>{error && <div role="alert" className="error" style={{marginTop:14}}>{error}</div>}</div>
      <div className="panel" style={{background:"#f1f4e9"}}><div className="eyebrow">Qué esperar</div><h2 style={{fontFamily:"Fraunces,serif",fontWeight:500,margin:"8px 0 14px"}}>Una ventana al futuro</h2><p className="hint" style={{fontSize:14}}>La respuesta que verás es fija y demostrativa. No se guarda la fotografía y no hay un modelo de visión procesándola.</p><div className="alert-note" style={{marginTop:18}}>Si buscas orientación sobre alimentación infantil, consulta con un profesional de salud o nutrición.</div>{result && <div className="success" role="status" style={{marginTop:20}}><span className="chip">Respuesta simulada</span><h3 style={{fontFamily:"Fraunces,serif",fontWeight:500,fontSize:23,margin:"12px 0 5px"}}>{result.suggested_dish}</h3><p style={{margin:0,lineHeight:1.6}}>{result.message}</p></div>}</div>
    </section>
  </main></RequireSession>;
}
