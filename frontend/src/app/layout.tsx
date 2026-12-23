import type { Metadata } from "next";
import Link from "next/link";
import "./globals.css";
import { Providers } from "./providers";

export const metadata: Metadata = {
  title: "OpenLingo School — Parent & Student Portal",
  description: "Open-source Duolingo-inspired curriculum, video curation, and study habit portal.",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body>
        <Providers>
          <header className="border-b border-slate-200 bg-white">
            <div className="mx-auto flex max-w-6xl items-center justify-between px-4 py-3">
              <Link href="/" className="text-lg font-extrabold tracking-tight text-slate-900">
                OpenLingo <span className="text-brand-green">School</span>
              </Link>
              <nav className="flex items-center gap-4 text-sm font-semibold">
                <Link href="/student" className="rounded-lg px-3 py-1.5 text-slate-700 hover:bg-slate-100">
                  Student Path
                </Link>
                <Link href="/parent" className="rounded-lg bg-slate-900 px-3 py-1.5 text-white hover:bg-slate-800">
                  Parent Portal
                </Link>
              </nav>
            </div>
          </header>
          <main className="mx-auto max-w-6xl px-4 py-6">{children}</main>
        </Providers>
      </body>
    </html>
  );
}
