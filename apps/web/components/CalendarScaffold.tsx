"use client";

import { useMemo, useState } from "react";

const dayNames = ["Lun", "Mar", "Mié", "Jue", "Vie", "Sáb", "Dom"];
const monthNames = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre"];

export function CalendarScaffold() {
  const [monthOffset, setMonthOffset] = useState(0);
  const { year, month, cells, today } = useMemo(() => {
    const now = new Date();
    const base = new Date(now.getFullYear(), now.getMonth() + monthOffset, 1);
    const yearValue = base.getFullYear();
    const monthValue = base.getMonth();
    const firstDay = (base.getDay() + 6) % 7;
    const currentDays = new Date(yearValue, monthValue + 1, 0).getDate();
    const previousDays = new Date(yearValue, monthValue, 0).getDate();
    const values = Array.from({ length: 42 }, (_, index) => {
      const dayNumber = index - firstDay + 1;
      if (dayNumber < 1) return { day: previousDays + dayNumber, current: false, key: `p-${index}` };
      if (dayNumber > currentDays) return { day: dayNumber - currentDays, current: false, key: `n-${index}` };
      return { day: dayNumber, current: true, key: `c-${index}` };
    });
    return { year: yearValue, month: monthValue, cells: values, today: monthOffset === 0 ? now.getDate() : -1 };
  }, [monthOffset]);

  return <section className="panel"><div style={{display:"flex",alignItems:"center",justifyContent:"space-between",gap:12,marginBottom:18}}><div><div className="eyebrow">Tu semana, a tu ritmo</div><h2 style={{fontFamily:"Fraunces,serif",fontWeight:500,margin:"7px 0 0",textTransform:"capitalize"}}>{monthNames[month]} {year}</h2></div><div className="toolbar"><button className="filter-button" onClick={() => setMonthOffset((value) => value - 1)} aria-label="Mes anterior">←</button><button className="filter-button" onClick={() => setMonthOffset(0)}>Hoy</button><button className="filter-button" onClick={() => setMonthOffset((value) => value + 1)} aria-label="Mes siguiente">→</button></div></div><div className="cal-grid">{dayNames.map((day) => <div className="cal-head" key={day}>{day}</div>)}{cells.map((cell) => <div className={`cal-day ${cell.current ? "" : "muted"} ${cell.current && cell.day === today ? "today" : ""}`} key={cell.key}>{cell.day}{cell.current && cell.day === today && <div style={{fontSize:9,color:"#285d4b",marginTop:5}}>Hoy</div>}</div>)}</div><div className="success" style={{marginTop:18}}>Todavía no has planificado comidas. Cuando esta función esté disponible, podrás organizarlas aquí.</div></section>;
}
