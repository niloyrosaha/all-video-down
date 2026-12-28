"use client";
import { useEffect, useState } from "react";
import { stores } from "../lib/site";
import { Next } from "./icons";

function mine(): string {
  const agent = navigator.userAgent;
  if (/Mobile/.test(agent) && !/Firefox/.test(agent)) return "";  // phones other than Firefox have no extensions
  return /Firefox/.test(agent) ? "firefox" : /Edg\//.test(agent) ? "edge" : /Chrome/.test(agent) ? "chrome" : "";
}

/** One row for each store, with the visitor's own browser marked. */
export function Stores() {
  const [browser, setBrowser] = useState("");
  useEffect(() => setBrowser(mine()), []);
  return (
    <ul className="stores">
      {stores.map((s) => {
        const inside = <><span className={`dot ${s.id}`} aria-hidden="true">{s.name[0]}</span>
          <span><b>{s.url ? `Add to ${s.name}` : s.store}</b><small>{s.id === browser ? "This is your browser" : s.also}</small></span>
          {s.url ? <Next /> : <em>Coming soon</em>}</>;
        return <li key={s.id} className={s.id === browser ? "yours" : undefined}>
          {s.url ? <a href={s.url} rel="noopener">{inside}</a> : <div>{inside}</div>}</li>;
      })}
    </ul>
  );
}
