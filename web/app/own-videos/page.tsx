import type { Metadata } from "next";
import { Page } from "../../components/Shell";

export const metadata: Metadata = { title: "Save your own private videos", description: "How to get copies of private videos you posted on TikTok, Facebook and Instagram.", alternates: { canonical: "/own-videos/" } };

export default function OwnVideos() {
  return (
    <Page title="Save your own private videos" intro="TikTok, Facebook and Instagram can give you copies of videos you posted, even private ones. You do it inside your own account. Menu names can differ a little on your device.">
      <h2>TikTok</h2>
      <ol><li>Open the TikTok app, go to your profile and open the video.</li><li>Tap Share, or the three dots.</li><li>Tap Save video.</li></ol>
      <h2>Facebook, one video</h2>
      <ol><li>Open the video on your profile.</li><li>Open the three-dot menu and look for Download video.</li><li>If it isn't there, use the export below.</li></ol>
      <h2>Instagram, or many Facebook videos</h2>
      <ol><li>In either app, open Settings, then Accounts Center.</li><li>Choose Your information and permissions, then Export your information.</li><li>Choose Create export, then pick your profile and your videos.</li><li>Download the file when Meta says it's ready. It can hold other private details, so keep it safe.</li></ol>
      <h2>Someone else's private video</h2>
      <p>Ask them to send it to you. They chose who can see it, so we can't help with that one.</p>
      <p className="note">Never give your password to a site that promises to save private videos.</p>
    </Page>
  );
}
