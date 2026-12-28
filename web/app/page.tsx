import type { Metadata } from "next";
import Link from "next/link";
import { Check, Down, LinkIcon, Mark, Next } from "../components/icons";
import { Shell } from "../components/Shell";
import { Stores } from "../components/Stores";
import { Tool } from "../components/Tool";
import { Waves } from "../components/Waves";

export const metadata: Metadata = { alternates: { canonical: "/" } };

const safety = [
  ["Never asks for your password", "There's no account and no sign-in. We don't read your cookies or logins, on the site or in the extension."],
  ["Files leave within an hour", "Each file gets a long random address that can't be guessed, and is deleted from our server within an hour."],
  ["Nothing follows you", "No ads, no trackers and no scripts from other companies. Your browser never has to contact the video sites."],
  ["Owners stay in control", "Private videos stay private. If a video of yours should not be saved here, ask us and we'll block it."],
];

const questions = [
  ["Which videos can I save?", "Public videos from TikTok, Facebook and Instagram that are yours or that you have permission to keep, up to 30 minutes and 300 MB."],
  ["Is it free?", "Yes, and you don't need an account. There's a fair-use limit for each internet address, so everyone gets a turn."],
  ["Why can't it save a private video?", "The owner chose who can watch it, and those sites only show it to people who are signed in. We never sign in for you. For your own private videos, use the site's own save option."],
  ["Why did a public Instagram video fail?", "Instagram sometimes refuses to show public posts to anyone who isn't signed in. Trying again later often helps."],
  ["Does it remove watermarks?", "No. You get the copy the site provides."],
  ["Does it work on my phone?", "Yes, in your phone's browser. The extension is for computers, and for Firefox on Android."],
];

export default function Home() {
  return (
    <Shell>
      <section className="hero">
        <Waves />
        <div className="wrap">
          <Link href="/#extension" className="news"><b>New</b>Save from any tab with our browser extension<Next /></Link>
          <h1>Download your <span>TikTok, Facebook and Instagram</span> videos</h1>
          <p className="lead">Paste a link, choose the quality and save the file. Free, with no account.</p>
          <Tool />
          <ul className="facts"><li><Check />Free</li><li><Check />No account</li><li><Check />No ads or trackers</li></ul>
        </div>
      </section>

      <section id="how" className="wrap block">
        <h2>From link to file in three steps</h2>
        <div className="steps">
          <div className="card">
            <div className="scene paste" aria-hidden="true">
              <div className="menu"><i /><i /><b><LinkIcon />Copy link</b><i /></div>
              <div className="slip"><LinkIcon />instagram.com/reel/...</div>
            </div>
            <h3>Copy the link</h3>
            <p>Open the video, tap Share, then Copy link. Paste it in the box above.</p>
          </div>
          <div className="card">
            <div className="scene pick" aria-hidden="true">
              <div className="thumb"><Down /></div>
              <div className="picks"><span>1080p</span><span className="on">720p</span><span>480p</span></div>
            </div>
            <h3>Choose the quality</h3>
            <p>Check it's the right video, then pick a size that suits your storage.</p>
          </div>
          <div className="card">
            <div className="scene save" aria-hidden="true">
              <div className="file"><span><Down /></span><div><b>My video.mp4</b><div className="bar"><i /></div></div><Check /></div>
              <div className="file under" /><div className="file under more" />
            </div>
            <h3>Save the file</h3>
            <p>You get a normal video file that plays on any phone or computer.</p>
          </div>
        </div>
      </section>

      <section id="extension" className="wrap block split">
        <div>
          <h2>Skip the copying. Use the extension.</h2>
          <p className="lead">On a video page, click the Namao button. The video opens here, ready to save.</p>
          <Stores />
          <p className="fine">It works only when you click it, and sends us nothing but that video's link. <Link href="/extension/">How to install it</Link></p>
        </div>
        <div className="browser" aria-hidden="true">
          <div className="bar"><i /><i /><i /><span>tiktok.com/@you/video</span><b><Mark /></b></div>
          <div className="stage"><div className="post"><Down /></div><div className="lines"><i /><i /><i /></div></div>
          <div className="tip">Save with Namao</div>
        </div>
      </section>

      <section id="safety" className="wrap block">
        <h2>Careful with you, and with other people's videos</h2>
        <dl className="safety">{safety.map(([name, text]) => <div key={name}><dt>{name}</dt><dd>{text}</dd></div>)}</dl>
      </section>

      <section className="wrap block">
        <div className="callout">
          <div><h2>Looking for your own private videos?</h2><p>TikTok, Facebook and Instagram can give you copies of everything you posted. We'll show you where.</p></div>
          <Link href="/own-videos/" className="button">See how</Link>
        </div>
      </section>

      <section id="questions" className="wrap block narrow">
        <h2>Questions</h2>
        {questions.map(([q, a]) => <details key={q}><summary>{q}</summary><p>{a}</p></details>)}
      </section>
    </Shell>
  );
}
