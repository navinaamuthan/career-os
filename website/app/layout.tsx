import type { Metadata } from "next";
import "./globals.css";
import { getProfile } from "@/lib/profile";

const profile = getProfile();

export const metadata: Metadata = {
  title: `${profile.personal.full_name} — Mechanical Engineering`,
  description:
    profile.objective?.slice(0, 160) ||
    "Mechanical engineering portfolio — energy systems, simulation, and industrial optimization.",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
