import type { Metadata } from "next";
import Link from "next/link";
import { Page } from "../../components/Shell";
import { UPDATED } from "../../lib/site";

export const metadata: Metadata = { title: "Terms", alternates: { canonical: "/terms/" } };

export default function Terms() {
  return (
    <Page title="Terms" intro={`By using Namao you agree to these terms. Updated ${UPDATED}.`}>
      <h2>What you may save</h2>
      <ul><li>Save only videos that are yours, or that you have permission to save.</li><li>Don't repost, sell or edit someone else's video without their permission.</li><li>You are responsible for following the law where you live and the rules of the site a video comes from.</li></ul>
      <h2>What we don't do</h2>
      <ul><li>We don't open private videos, sign in to other sites, or remove watermarks or copy protection.</li><li>We don't keep a library of videos. Files are deleted within an hour.</li></ul>
      <h2>Fair use of the service</h2>
      <ul><li>Don't overload the service, get around its limits, or run automated requests against it.</li><li>We may limit, pause or refuse use to protect the service or other people.</li></ul>
      <h2>No promise of availability</h2>
      <p>The service is free and provided as it is. Other sites change often, so some videos may not work, and we may change or stop the service.</p>
      <h2>Video owners</h2>
      <p>If a video of yours should not be saved here, <Link href="/report/">ask us to block it</Link>.</p>
      <h2>Other companies</h2>
      <p>Namao is not owned by or connected with TikTok, Facebook, Instagram or their owners. Their names belong to them.</p>
    </Page>
  );
}
