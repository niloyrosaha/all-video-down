"use client";
import Link from "next/link";
import { useEffect, useRef, useState } from "react";
import { call, until, type Video } from "../lib/api";
import { explain } from "../lib/errors";
import { Down, LinkIcon } from "./icons";

type Step = { status: string; place?: number | null; progress?: number };
type Found = { status: string; video: Video };
const clock = (s: number) => `${Math.floor(s / 60)}:${String(Math.floor(s % 60)).padStart(2, "0")}`;
// Bigger than 1080p is offered but not chosen for people: those files are huge.
const usual = (all: Video["qualities"]) => (all.find((q) => !q.height || q.height <= 1080) ?? all[all.length - 1]).id;
const label = (height: number | null) => height === 2160 ? "4K" : `${height}p`;
const names: Record<string, string> = { tiktok: "TikTok", facebook: "Facebook", instagram: "Instagram" };

export function Tool() {
  const [link, setLink] = useState("");
  const [looking, setLooking] = useState<Step | null>(null);
  const [lookup, setLookup] = useState("");
  const [video, setVideo] = useState<Video | null>(null);
  const [quality, setQuality] = useState("");
  const [job, setJob] = useState<Step | null>(null);
  const [file, setFile] = useState("");
  const [error, setError] = useState("");
  const [canPaste, setCanPaste] = useState(false);
  const input = useRef<HTMLInputElement>(null);
  const result = useRef<HTMLHeadingElement>(null);
  const work = useRef<AbortController>(null);

  const begin = () => { work.current?.abort(); return (work.current = new AbortController()).signal; };
  const reset = () => { setVideo(null); setJob(null); setFile(""); setError(""); };

  async function find(text: string) {
    // Share menus often copy a sentence around the link.
    const url = text.match(/https?:\/\/\S+/)?.[0] ?? text.trim();
    if (!url) { input.current?.focus(); return; }
    const signal = begin();
    reset(); setLooking({ status: "queued" });
    try {
      const { id } = await call<{ id: string }>("lookups", { url });
      const found = await until<Step | Found>(`lookups/${id}`, (step) => setLooking(step as Step), signal) as Found;
      setLookup(id); setVideo(found.video); setQuality(usual(found.video.qualities));
      requestAnimationFrame(() => result.current?.focus({ preventScroll: false }));
    } catch (e) { if (signal.aborted) return; setError((e as Error).message); }
    setLooking(null);
  }

  async function download() {
    const signal = begin();
    setError(""); setJob({ status: "queued" });
    try {
      const { id } = await call<{ id: string }>("downloads", { lookup, quality });
      await until<Step>(`downloads/${id}`, setJob, signal);
      setFile(`/api/files/${id}`);
    } catch (e) { if (signal.aborted) return; setError((e as Error).message); }
    setJob(null);
  }

  async function paste() {
    try { const text = await navigator.clipboard.readText(); setLink(text); if (text) find(text); }
    catch { input.current?.focus(); }
  }

  useEffect(() => {
    setCanPaste(!!navigator.clipboard?.readText);
    const open = () => {  // the browser extension opens the site as /#link=...
      const shared = new URLSearchParams(location.hash.slice(1)).get("link");
      if (!shared) return;
      history.replaceState(null, "", location.pathname);
      setLink(shared); find(shared);
    };
    open();
    addEventListener("hashchange", open);
    return () => { removeEventListener("hashchange", open); work.current?.abort(); };
  }, []);

  const line = (step: Step, doing: string) =>
    step.status === "queued" ? (step.place && step.place > 1 ? `You're number ${step.place} in line` : "Starting") : doing;

  return (
    <div className="tool">
      <form onSubmit={(e) => { e.preventDefault(); find(link); }}>
        <label htmlFor="link">Paste a video link</label>
        <div className="field">
          <LinkIcon />
          <input id="link" ref={input} value={link} onChange={(e) => setLink(e.target.value)} inputMode="url" maxLength={2000}
            autoComplete="off" autoCapitalize="off" spellCheck={false} placeholder="https://www.instagram.com/reel/..." aria-describedby="problem" />
          {canPaste && <button type="button" className="ghost" onClick={paste}>Paste</button>}
          <button className="button" disabled={!!looking}>{looking ? "Finding" : "Find video"}</button>
        </div>
      </form>

      <div aria-live="polite">
        {looking && <div className="wait"><span className="pulse" />{line(looking, "Getting the video's details")}</div>}
      </div>
      <div id="problem" role="alert">
        {error && <p className="problem">{explain(error)}{" "}
          {error === "private_video" && <Link href="/own-videos/">If it's your own video, here's how to save it.</Link>}</p>}
      </div>

      {video && (
        <section className="found" aria-labelledby="found">
          {video.picture ? <img src={video.picture} alt="" width="120" height="160" /> : <span className="blank"><Down /></span>}
          <div className="about">
            <h2 id="found" ref={result} tabIndex={-1}>{video.title}</h2>
            <p>{[names[video.platform], video.author, video.duration && clock(video.duration)].filter(Boolean).join(", ")}</p>
          </div>
          <div className="act">
            {file ? <>
              <a className="button wide" href={file} download><Down />Save file</a>
              <p className="fine">We delete this file within an hour. <button className="text" onClick={() => { reset(); setLink(""); input.current?.focus(); }}>Save another video</button></p>
            </> : job ? <div role="status">
              <p>{line(job, job.progress && job.progress > 1 ? `Preparing your file, ${job.progress}%` : "Preparing your file")}</p>
              <progress max={100} value={job.progress ?? 0} aria-label="Download progress" />
            </div> : <>
              {video.qualities[0].height && <fieldset>
                <legend>Quality</legend>
                {video.qualities.map((q) => (
                  <label key={q.id} className="chip"><input type="radio" name="quality" checked={quality === q.id} onChange={() => setQuality(q.id)} /><span>{label(q.height)}</span></label>
                ))}
              </fieldset>}
              <button className="button wide" onClick={download}><Down />Download</button>
              <p className="fine">Only download videos that are yours or that you have permission to save. <Link href="/terms/">Terms</Link></p>
            </>}
          </div>
        </section>
      )}
      <noscript><p className="problem">Namao needs JavaScript to find videos. Please turn it on for this site.</p></noscript>
    </div>
  );
}
