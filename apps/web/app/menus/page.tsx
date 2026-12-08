"use client";

import { useCallback, useEffect, useState } from "react";
import { DishCard } from "@/components/DishCard";
import { RequireSession } from "@/components/RequireSession";
import { fetchMenus, type Dish } from "@/lib/api";
import { getSessionId } from "@/lib/session";

const filters = [["preferred", "Preferidos"], ["caloric", "Según calorías"], ["healthy", "Más vegetales"]] as const;

export default function MenusPage() {
  const [filter, setFilter] = useState<string>("preferred");
  const [ingredient, setIngredient] = useState("");
  const [search, setSearch] = useState("");
  const [dishes, setDishes] = useState<Dish[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const load = useCallback(async (selectedFilter: string, query: string) => {
    setLoading(true);
    setError("");
    try {
      const result = await fetchMenus(selectedFilter, query, getSessionId());
      setDishes(result.items);
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : "No se pudieron cargar los menús.");
      setDishes([]);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => { void load(filter, ingredient); }, [filter, ingredient, load]);

  function submitSearch(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setIngredient(search.trim());
  }

  return <RequireSession><main><section className="hero"><div className="eyebrow">Pequeñas ideas, buenos momentos · 03 / 04</div><h1>¿Qué se cocina hoy?</h1><p>Explora platos sencillos con ingredientes familiares. Filtra la lista o busca por aquello que ya tienes en casa.</p></section>
    <section className="panel" style={{marginBottom:20}}><div className="toolbar" role="group" aria-label="Filtrar menús">{filters.map(([value,label]) => <button key={value} className={`filter-button ${filter===value?"selected":""}`} aria-pressed={filter===value} onClick={() => setFilter(value)}>{label}</button>)}</div><form className="search-row" onSubmit={submitSearch} style={{marginTop:16}}><input className="search-input" value={search} onChange={(event) => setSearch(event.target.value)} placeholder="Busca un ingrediente, por ejemplo quinua" aria-label="Buscar por ingrediente"/><button className="btn" type="submit">Buscar</button>{ingredient && <button className="btn secondary" type="button" onClick={() => {setSearch("");setIngredient("");}}>Limpiar</button>}</form></section>
    {loading ? <div className="panel" role="status">Buscando ideas para ti…</div> : error ? <div className="error" role="alert">{error}</div> : dishes.length ? <><p className="hint" style={{margin:"0 0 14px"}}>{dishes.length} ideas encontradas{ingredient ? ` con “${ingredient}”` : ""}. Las calorías son valores de demostración.</p><section className="grid three">{dishes.map((dish) => <DishCard key={dish.id} dish={dish}/>)}</section></> : <div className="panel"><h2 style={{fontFamily:"Fraunces,serif",fontWeight:500}}>No encontramos coincidencias</h2><p className="hint">Prueba con otro ingrediente o cambia el filtro.</p></div>}
  </main></RequireSession>;
}
