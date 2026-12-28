import Link from "next/link";
import { Page } from "../components/Shell";

export default function NotFound() {
  return <Page title="This page isn't here" intro="The address may have changed, or the file you saved a link to was deleted after an hour."><p><Link href="/" className="button">Save a video</Link></p></Page>;
}
