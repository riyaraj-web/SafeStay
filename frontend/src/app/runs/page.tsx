'use client'

import Link from 'next/link'
import { useEffect, useState } from 'react'
import { getRuns } from '@/lib/api'

type Run = { id: number; goal: string; status: string; total_tool_calls: number }

export default function RunsPage() {
  const [runs, setRuns] = useState<Run[]>([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    const token = localStorage.getItem('safestay-access-token')
    if (!token) {
      setLoading(false)
      return
    }
    getRuns(token).then((data) => setRuns(data.runs)).catch(() => setRuns([])).finally(() => setLoading(false))
  }, [])

  return (
    <main className="mx-auto min-h-screen max-w-5xl px-5 py-12">
      <p className="text-sm font-bold uppercase tracking-wider text-teal-700">History</p>
      <h1 className="mt-2 text-3xl font-extrabold text-slate-900">Agent runs</h1>
      <div className="mt-8 space-y-3">
        {loading && <p className="text-slate-500">Loading run history...</p>}
        {!loading && runs.length === 0 && (
          <div className="rounded-2xl border border-dashed border-slate-300 p-8 text-center text-slate-500">No saved agent runs yet.</div>
        )}
        {runs.map((run) => (
          <Link key={run.id} href={`/?run=${run.id}`} className="flex items-center justify-between rounded-2xl border border-slate-200 bg-white p-5 shadow-sm hover:border-teal-300">
            <div><p className="font-bold text-slate-900">{run.goal}</p><p className="mt-1 text-sm text-slate-500">{run.total_tool_calls} tool calls</p></div>
            <span className="rounded-full bg-emerald-50 px-3 py-1 text-xs font-bold text-emerald-700">{run.status}</span>
          </Link>
        ))}
      </div>
    </main>
  )
}
