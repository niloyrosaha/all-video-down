export type Video = {
  platform: string; title: string; author: string; duration: number | null; picture: string | null;
  qualities: { id: string; height: number | null }[];
};

export async function call<T>(path: string, body?: unknown): Promise<T> {
  let response: Response;
  try {
    response = await fetch(`/api/${path}`, body === undefined
      ? { cache: "no-store" }
      : { method: "POST", headers: { "Content-Type": "application/json", "X-Namao": "1" }, body: JSON.stringify(body) });
  } catch { throw new Error("offline"); }
  const data = await response.json().catch(() => ({}));
  if (!response.ok) throw new Error(data.error ?? "unavailable");
  return data as T;
}

/** Ask again until it is done, slower as time passes. Short network drops are forgiven. */
export async function until<T extends { status: string }>(path: string, onStep: (step: T) => void, signal: AbortSignal): Promise<T> {
  let misses = 0;
  for (let n = 0; ; n++) {
    signal.throwIfAborted();
    try {
      const step = await call<T>(path);
      signal.throwIfAborted();
      misses = 0;
      if (step.status === "ready") return step;
      onStep(step);
    } catch (error) {
      if (signal.aborted || !["offline", "unavailable"].includes((error as Error).message) || ++misses > 8) throw error;
    }
    await new Promise((done) => setTimeout(done, n < 5 ? 600 : n < 30 ? 1500 : 3000));
  }
}
