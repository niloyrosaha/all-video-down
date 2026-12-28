"use client";
import { useState } from "react";
import { call } from "../lib/api";
import { explain } from "../lib/errors";

export function Report() {
  const [kind, setKind] = useState("block");
  const [error, setError] = useState("");
  const [done, setDone] = useState<number | null>(null);
  const [sending, setSending] = useState(false);
  async function send(e: React.FormEvent<HTMLFormElement>) {
    e.preventDefault();
    const body = Object.fromEntries(new FormData(e.currentTarget));
    setError(""); setSending(true);
    try { setDone((await call<{ id: number }>("reports", body)).id); }
    catch (x) { setError((x as Error).message); }
    setSending(false);
  }
  if (done !== null) return <p className="note" role="status">We have your message. Its number is <b>{done}</b>. Keep it in case you write again.</p>;
  return (
    <form className="form" onSubmit={send}>
      <label>What is this about?
        <select name="kind" value={kind} onChange={(e) => setKind(e.target.value)}>
          <option value="block">Block a video that is mine</option>
          <option value="security">A security problem</option>
          <option value="other">Something else, or my data</option>
        </select></label>
      {kind === "block" && <label>Video link<input name="url" type="url" required maxLength={2000} placeholder="https://" /></label>}
      <label>Your name<input name="name" required minLength={2} maxLength={120} autoComplete="name" /></label>
      <label>Email<input name="email" type="email" required maxLength={200} autoComplete="email" /></label>
      <label>{kind === "block" ? "How can we tell the video is yours?" : "Your message"}<textarea name="reason" required minLength={10} maxLength={3000} rows={5} /></label>
      <div role="alert">{error && <p className="problem">{explain(error)}</p>}</div>
      <button className="button wide" disabled={sending}>{sending ? "Sending" : "Send"}</button>
    </form>
  );
}
