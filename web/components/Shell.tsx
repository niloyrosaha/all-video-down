import Link from "next/link";
import { Mark } from "./icons";

const links = [["/#how", "How it works"], ["/#extension", "Extension"], ["/#safety", "Safety"], ["/#questions", "Questions"]];

export function Shell({ children }: { children: React.ReactNode }) {
  return (
    <>
      <a className="skip" href="#main">Skip to content</a>
      <header className="top">
        <div className="wrap">
          <Link href="/" className="brand"><Mark />Namao</Link>
          <nav aria-label="Main">{links.map(([href, name]) => <Link key={href} href={href}>{name}</Link>)}</nav>
          <Link href="/extension/" className="button small">Get the extension</Link>
        </div>
      </header>
      <main id="main">{children}</main>
      <footer>
        <div className="wrap">
          <p className="brand"><Mark />Namao</p>
          <nav aria-label="Footer">
            <Link href="/extension/">Extension</Link>
            <Link href="/own-videos/">Your own private videos</Link>
            <Link href="/report/">Report or block a video</Link>
            <Link href="/terms/">Terms</Link>
            <Link href="/privacy/">Privacy</Link>
          </nav>
          <p className="fine">Namao is not owned by or connected with TikTok, Facebook or Instagram. Save only videos that are yours or that you have permission to keep.</p>
        </div>
      </footer>
    </>
  );
}

export function Page({ title, intro, children }: { title: string; intro?: string; children: React.ReactNode }) {
  return <Shell><article className="page"><h1>{title}</h1>{intro && <p className="lead">{intro}</p>}{children}</article></Shell>;
}
