import type { Metadata } from 'next'
import Link from 'next/link'
import './globals.css'

export const metadata: Metadata = {
  title: 'SafeStay - AI-Powered Safe Accommodation',
  description: 'Find safe PG and rental accommodation in Noida/NCR with AI assistance',
}

export default function RootLayout({
  children,
}: {
  children: React.ReactNode
}) {
  return (
    <html lang="en">
      <body>
        <header className="sticky top-0 z-50 border-b border-slate-200/80 bg-white/90 backdrop-blur">
          <nav className="mx-auto flex max-w-7xl items-center justify-between px-5 py-4" aria-label="Primary navigation">
            <Link href="/" className="font-heading text-lg font-extrabold tracking-tight text-slate-900">SafeStay</Link>
            <div className="flex items-center gap-5 text-sm font-semibold text-slate-600">
              <Link href="/" className="hover:text-teal-700">Search</Link>
              <Link href="/preferences" className="hover:text-teal-700">Preferences</Link>
              <Link href="/runs" className="hover:text-teal-700">Run history</Link>
            </div>
          </nav>
        </header>
        {children}
      </body>
    </html>
  )
}
