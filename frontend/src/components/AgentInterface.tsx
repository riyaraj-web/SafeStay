'use client'

import { useState, useEffect } from 'react'
import { Send, Loader2 } from 'lucide-react'
import { startAgentRun, AgentEvent } from '@/lib/api'
import AgentTrace from './AgentTrace'
import ListingCard from './ListingCard'

export default function AgentInterface() {
  const [query, setQuery] = useState('')
  const [isRunning, setIsRunning] = useState(false)
  const [events, setEvents] = useState<AgentEvent[]>([])
  const [listings, setListings] = useState<any[]>([])
  const [message, setMessage] = useState('')
  const [hasCompleted, setHasCompleted] = useState(false)
  const [approval, setApproval] = useState<{ runId?: number; data: any } | null>(null)

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!query.trim() || isRunning) return

    setIsRunning(true)
    setEvents([])
    setListings([])
    setMessage('')
    setHasCompleted(false)

    await startAgentRun(
      query,
      // onEvent
      (event) => {
        setEvents(prev => [...prev, event])

        if (event.type === 'complete') {
          setMessage(event.data.final_response?.message || 'Complete')
          setListings(event.data.final_response?.listings || [])
          setHasCompleted(true)
        } else if (event.type === 'error') {
          setMessage('Error: ' + event.data.message)
        } else if (event.type === 'approval') {
          setApproval({ data: event.data })
        }
      },
      // onComplete
      () => {
        setIsRunning(false)
      },
      // onError
      (error) => {
        setMessage('Error: ' + error)
        setIsRunning(false)
      }
    )
  }

  return (
    <div className="agent-background min-h-screen">
      <div className="container mx-auto px-4 py-8">
        <div className="mb-8">
          <h1 className="text-3xl font-bold text-gray-900 mb-2">SafeStay AI Agent</h1>
          <p className="text-gray-600">Describe your accommodation needs in natural language</p>
        </div>

        {/* Query Input */}
        <div className="bg-white rounded-lg shadow-lg p-6 mb-8">
          <form onSubmit={handleSubmit}>
            <div className="flex gap-4">
              <input
                type="text"
                value={query}
                onChange={(e) => setQuery(e.target.value)}
                placeholder="e.g., Find a safe PG near Sector 62 under ₹12k for a woman working night shifts"
                className="flex-1 px-4 py-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-indigo-500"
                disabled={isRunning}
              />
              <button
                type="submit"
                disabled={isRunning || !query.trim()}
                className="bg-indigo-600 text-white px-6 py-3 rounded-lg font-semibold hover:bg-indigo-700 disabled:bg-gray-400 disabled:cursor-not-allowed flex items-center gap-2"
              >
                {isRunning ? (
                  <>
                    <Loader2 className="w-5 h-5 animate-spin" />
                    Thinking...
                  </>
                ) : (
                  <>
                    <Send className="w-5 h-5" />
                    Search
                  </>
                )}
              </button>
            </div>
          </form>
        </div>

        {/* Results Grid */}
        <div className="grid lg:grid-cols-3 gap-8">
          {/* Agent Trace Sidebar */}
          <div className="lg:col-span-1">
            <AgentTrace events={events} isRunning={isRunning} />
          </div>

          {/* Results Area */}
          <div className="lg:col-span-2">
            {message && (
              <div className="bg-white rounded-lg shadow p-6 mb-6">
                <h2 className="text-xl font-semibold mb-4">
                  {hasCompleted && listings.length === 0 ? 'No matching listings' : 'Agent Response'}
                </h2>
                <p className="text-gray-700 whitespace-pre-wrap">{message}</p>
              </div>
            )}

            {approval && (
              <div className="fixed inset-0 z-[70] flex items-center justify-center bg-slate-950/40 p-4" role="dialog" aria-modal="true" aria-labelledby="approval-title">
                <div className="w-full max-w-md rounded-3xl bg-white p-6 shadow-2xl">
                  <p className="text-xs font-bold uppercase tracking-wider text-amber-700">Human approval required</p>
                  <h2 id="approval-title" className="mt-2 text-xl font-extrabold text-slate-900">Approve the outbound message?</h2>
                  <p className="mt-3 text-sm leading-relaxed text-slate-600">SafeStay can draft a landlord enquiry, but no message will be sent without your explicit approval.</p>
                  <div className="mt-6 flex justify-end gap-3">
                    <button type="button" onClick={() => setApproval(null)} className="rounded-xl border border-slate-300 px-4 py-2.5 text-sm font-bold text-slate-700">Decline</button>
                    <button type="button" onClick={() => setApproval(null)} className="rounded-xl bg-teal-700 px-4 py-2.5 text-sm font-bold text-white">Approve draft</button>
                  </div>
                </div>
              </div>
            )}

            {listings.length > 0 && (
              <div>
                <h2 className="text-2xl font-bold mb-4">Recommended Listings</h2>
                <div className="space-y-4">
                  {listings.map((listing, idx) => (
                    <ListingCard key={listing.id} listing={listing} rank={idx + 1} />
                  ))}
                </div>
              </div>
            )}

            {!isRunning && events.length === 0 && (
              <div className="bg-white rounded-lg shadow p-12 text-center text-gray-500">
                <p>Enter your requirements above to get started</p>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  )
}
