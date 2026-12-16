import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "ActionLens AI — meeting notes that write themselves",
  description:
    "Paste a meeting transcript and get the decisions, the action items with owners and deadlines, the open questions and a short summary.",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en-GB">
      <body>{children}</body>
    </html>
  );
}
