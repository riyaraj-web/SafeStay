'use client'

import { useState } from 'react'
import { ArrowRight, BadgeCheck, Eye, MapPin, ShieldCheck, Wallet } from 'lucide-react'
import AgentInterface from '@/components/AgentInterface'
import { Button } from '@/components/ui/Button'

const FEATURES = [
  {
    icon: ShieldCheck,
    title: "Safety, scored transparently",
    body: "Every home gets a score built from six checkable dimensions: distance to police and hospital, main-road access, street lighting, transport, and tenant reviews — each with its own confidence and source.",
  },
  {
    icon: Eye,
    title: "Shows its reasoning",
    body: "The agent lays out its plan, shows every tool call with its inputs and outputs, and re-plans when its own critic finds a claim it cannot back up.",
  },
  {
    icon: Wallet,
    title: "Scam and rent checks built in",
    body: "Deposits that look too good get flagged, rent is compared against the area median, and anything suspicious is surfaced before you waste a visit.",
  },
]

const EXAMPLE_PROMPTS = [
  "Find safe PG in Sector 62 under ₹12000",
  "2BHK near Botanical Garden Metro, girls only, under ₹20k",
  "1BHK apartment close to DLF Cyberhub with parking",
]

export default function Home() {
  const [showAgent, setShowAgent] = useState(false)

  return (
    <div className="flex min-h-screen flex-col">
      {!showAgent ? (
        <div>
          {/* Hero Section */}
          <section
            className="relative overflow-hidden bg-cover bg-center"
            style={{ backgroundImage: "url('/pg-room.jpg')" }}
          >
            <div className="absolute inset-0 bg-slate-950/60" aria-hidden="true" />
            <div className="pointer-events-none absolute -left-32 top-0 h-96 w-96 rounded-full bg-brand-200/50 blur-3xl dark:bg-brand-900/30" aria-hidden="true" />
            <div className="pointer-events-none absolute -right-24 bottom-0 h-96 w-96 rounded-full bg-accent-100/60 blur-3xl dark:bg-amber-900/20" aria-hidden="true" />
            <div className="relative mx-auto max-w-7xl px-4 py-20 sm:px-6 lg:py-28">
              <div className="mx-auto max-w-3xl text-center">
                <p className="animate-fade-up inline-flex items-center gap-2 rounded-full border border-white/40 bg-white/10 px-4 py-1.5 text-sm font-semibold text-white backdrop-blur-sm">
                  <BadgeCheck className="h-4 w-4" aria-hidden="true" /> An explainable agent for renting in Noida and NCR
                </p>
                <h1 className="animate-fade-up mt-6 font-heading text-4xl font-extrabold tracking-tight text-white sm:text-5xl lg:text-6xl">
                  Find a safer home, and see exactly why it was recommended
                </h1>
                <p className="animate-fade-up mx-auto mt-6 max-w-2xl text-lg leading-relaxed text-slate-100">
                  SafeStay checks safety scores, scam signals, rent fairness, and commute times before it suggests anything — and it shows its full reasoning for every result.
                </p>
                <div className="animate-fade-up mt-9 flex flex-col items-center justify-center gap-3 sm:flex-row">
                  <Button size="lg" onClick={() => setShowAgent(true)}>
                    Start a search <ArrowRight className="h-4 w-4" aria-hidden="true" />
                  </Button>
                  <Button variant="secondary" size="lg">
                    See a live comparison
                  </Button>
                </div>
                <p className="mt-5 text-sm text-slate-200">
                  Free to try. No card required.
                </p>
              </div>
            </div>
          </section>

          {/* Features Section */}
          <section className="mx-auto max-w-7xl px-4 pb-20 sm:px-6" aria-labelledby="features-heading">
            <div className="mx-auto grid max-w-5xl gap-6 md:grid-cols-3">
              {FEATURES.map(({ icon: Icon, title, body }) => (
                <div
                  key={title}
                  className="rounded-3xl border border-slate-200 bg-white p-6 shadow-soft transition duration-300 hover:-translate-y-1 hover:shadow-lift dark:border-slate-800 dark:bg-slate-900"
                >
                  <div className="flex h-11 w-11 items-center justify-center rounded-2xl bg-brand-50 text-brand-700 dark:bg-brand-950 dark:text-brand-300">
                    <Icon className="h-5 w-5" aria-hidden="true" />
                  </div>
                  <h2 className="mt-4 font-heading text-lg font-bold text-slate-900 dark:text-white">{title}</h2>
                  <p className="mt-2 text-sm leading-relaxed text-slate-600 dark:text-slate-300">{body}</p>
                </div>
              ))}
            </div>
          </section>

          {/* Examples Section */}
          <section className="border-y border-slate-200 bg-white py-16 dark:border-slate-800 dark:bg-slate-900/50" aria-labelledby="examples-heading">
            <div className="mx-auto max-w-4xl px-4 text-center sm:px-6">
              <h2 className="font-heading text-2xl font-extrabold text-slate-900 sm:text-3xl dark:text-white">Ask it like you would ask a friend</h2>
              <p className="mt-3 text-slate-600 dark:text-slate-300">Real phrasing works best. The agent parses area, budget, shift, and gender constraints on its own.</p>
              <ul className="mt-8 space-y-3">
                {EXAMPLE_PROMPTS.map((prompt) => (
                  <li
                    key={prompt}
                    className="mx-auto flex max-w-2xl items-center justify-between gap-4 rounded-2xl border border-slate-200 bg-white px-5 py-4 text-left shadow-soft dark:border-slate-800 dark:bg-slate-900"
                  >
                    <span className="text-sm font-medium text-slate-700 dark:text-slate-200">&ldquo;{prompt}&rdquo;</span>
                    <MapPin className="h-4 w-4 shrink-0 text-brand-600 dark:text-brand-400" aria-hidden="true" />
                  </li>
                ))}
              </ul>
              <Button size="lg" className="mt-8" onClick={() => setShowAgent(true)}>
                Try it now <ArrowRight className="h-4 w-4" aria-hidden="true" />
              </Button>
            </div>
          </section>

          {/* Demo Notice */}
          <section className="mx-auto max-w-7xl px-4 py-12 sm:px-6">
            <div className="rounded-2xl border-2 border-yellow-300 bg-gradient-to-r from-yellow-50 to-orange-50 p-6 shadow-sm">
              <p className="font-semibold text-yellow-900 mb-2">⚠️ Demo Application</p>
              <p className="text-sm text-yellow-800">
                All data in this application is synthetic and for demonstration purposes only. 
                Do not use this platform for actual rental decisions.
              </p>
            </div>
          </section>
        </div>
      ) : (
        <AgentInterface />
      )}
    </div>
  )
}
