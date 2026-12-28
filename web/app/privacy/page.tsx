import type { Metadata } from "next";
import Link from "next/link";
import { Page } from "../../components/Shell";
import { UPDATED } from "../../lib/site";

export const metadata: Metadata = { title: "Privacy", alternates: { canonical: "/privacy/" } };

export default function Privacy() {
  return (
    <Page title="Privacy" intro={`What we keep, why, and for how long. Updated ${UPDATED}.`}>
      <div className="table"><table>
        <thead><tr><th>What</th><th>Why</th><th>How long</th></tr></thead>
        <tbody>
          <tr><td>The link you paste</td><td>To find the video</td><td>Up to 1 hour</td></tr>
          <tr><td>The video file</td><td>So you can save it</td><td>Up to 1 hour</td></tr>
          <tr><td>Your internet address</td><td>To stop abuse, by counting requests</td><td>Up to 1 hour, in memory</td></tr>
          <tr><td>Your name, email and message, if you send a report</td><td>To check and answer it</td><td>Until it's closed, then 90 days</td></tr>
        </tbody>
      </table></div>
      <h2>What we don't use</h2>
      <p>We use no cookies, ads, analytics or trackers, and no scripts from other companies. We don't sell or share your details.</p>
      <h2>The browser extension</h2>
      <p>When you click it, it opens Namao with the address of the page you're on. It collects nothing else, and nothing at any other time.</p>
      <h2>Other sites</h2>
      <p>Our server fetches the video and its picture for you, so TikTok, Facebook and Instagram see our server's address, not yours.</p>
      <h2>Your choices</h2>
      <p>To see or delete what you sent us in a report, <Link href="/report/">write to us</Link> and give the report's number.</p>
    </Page>
  );
}
