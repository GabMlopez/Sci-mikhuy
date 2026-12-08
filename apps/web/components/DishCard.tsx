import type { Dish } from "@/lib/api";

export function DishCard({ dish }: { dish: Dish }) {
  return <article className="panel dish"><div className="dish-top"><span className="chip">Idea de menú</span><span style={{fontSize:12,color:"#65736d"}}>porción {dish.portion}</span></div><h3>{dish.name}</h3><p>{dish.ingredients.map((item) => item.name).join(" · ")}</p><div className="dish-meta"><span>{dish.portion_label}</span><strong>{dish.kcal} kcal</strong></div></article>;
}
