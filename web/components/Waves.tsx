"use client";
import { useEffect, useRef } from "react";

const LINES = 46;

/** The glowing ridge behind the tool. One still frame when the visitor prefers less motion. */
export function Waves() {
  const ref = useRef<HTMLCanvasElement>(null);
  useEffect(() => {
    const canvas = ref.current!;
    const pen = canvas.getContext("2d");
    if (!pen) return;
    const calm = matchMedia("(prefers-reduced-motion: reduce)");
    let width = 0, height = 0, frame = 0, last = 0, seen = true;
    let ink: CanvasGradient, fill: CanvasGradient;

    const measure = () => {
      const box = canvas.getBoundingClientRect(), scale = Math.min(devicePixelRatio, 1.5);
      width = box.width; height = box.height;
      canvas.width = width * scale; canvas.height = height * scale;
      pen.setTransform(scale, 0, 0, scale, 0, 0);
      ink = pen.createLinearGradient(0, 0, width, 0);
      for (const [stop, color] of [[0, "#5fd6c4"], [0.2, "#a8e64c"], [0.42, "#f0cf7a"], [0.62, "#3f8fd8"], [0.82, "#a8e64c"], [1, "#5fd6c4"]] as const) ink.addColorStop(stop, color);
      fill = pen.createLinearGradient(0, 0, 0, height);
      fill.addColorStop(0, "rgba(6,11,18,0)"); fill.addColorStop(1, "rgba(6,11,18,.94)");
    };
    const ridge = (x: number, k: number, t: number) => {
      const u = x / Math.max(width, 700);
      return height * (0.3 + k * 0.62)
        + Math.sin(u * 7.2 + t * 0.35 + k * 1.5) * height * 0.15 * (1 - k * 0.45)
        + Math.sin(u * 3.1 - t * 0.22 + k * 2.6) * height * 0.12;
    };
    const draw = (t: number) => {
      pen.clearRect(0, 0, width, height);
      const step = Math.max(8, width / 110);
      for (let i = 0; i < LINES; i++) {
        const k = i / (LINES - 1);
        pen.beginPath();
        for (let x = -step; x <= width + step; x += step) pen.lineTo(x, ridge(x, k * k, t));
        if (i === 0) {  // the lit crest: a wide soft pass under a thin bright one
          pen.strokeStyle = ink;
          for (const [size, alpha] of [[22, 0.05], [12, 0.09], [5, 0.2]]) { pen.lineWidth = size; pen.globalAlpha = alpha; pen.stroke(); }
        }
        pen.strokeStyle = ink; pen.lineWidth = i ? 1 : 1.6; pen.globalAlpha = i ? 0.5 * (1 - k) + 0.06 : 0.95; pen.stroke();
      }
      pen.globalAlpha = 1; pen.fillStyle = fill; pen.fillRect(0, height * 0.7, width, height * 0.3);
    };
    const loop = (now: number) => {
      frame = requestAnimationFrame(loop);
      if (now - last < 33) return;
      last = now; draw(now / 1000);
    };
    const restart = () => {
      cancelAnimationFrame(frame);
      if (calm.matches || !seen || document.hidden) draw(4); else frame = requestAnimationFrame(loop);
    };
    const resize = new ResizeObserver(() => { measure(); restart(); });
    const watch = new IntersectionObserver(([entry]) => { seen = entry.isIntersecting; restart(); });
    measure(); resize.observe(canvas); watch.observe(canvas);
    calm.addEventListener("change", restart); document.addEventListener("visibilitychange", restart);
    return () => {
      cancelAnimationFrame(frame); resize.disconnect(); watch.disconnect();
      calm.removeEventListener("change", restart); document.removeEventListener("visibilitychange", restart);
    };
  }, []);
  return <canvas ref={ref} className="waves" aria-hidden="true" />;
}
