import type { Metadata } from "next";
import { Page } from "../../components/Shell";
import { Report } from "../../components/Report";

export const metadata: Metadata = { title: "Report or block a video", alternates: { canonical: "/report/" } };

export default function ReportPage() {
  return <Page title="Report or block a video" intro="If a video is yours, we'll check your request and stop it from being saved here. You can also tell us about a security problem or ask about your data."><Report /></Page>;
}
