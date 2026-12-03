'use client'

import { useState } from 'react'

export default function PreferencesPage() {
  const [preferredArea, setPreferredArea] = useState('Sector 62')
  const [budget, setBudget] = useState('12000')
  const [gender, setGender] = useState('female')
  const [saved, setSaved] = useState(false)

  const savePreferences = (event: React.FormEvent) => {
    event.preventDefault()
    localStorage.setItem('safestay-preferences', JSON.stringify({
      preferredArea,
      budget: Number(budget),
      gender,
    }))
    setSaved(true)
  }

  return (
    <main className="mx-auto min-h-screen max-w-3xl px-5 py-12">
      <p className="text-sm font-bold uppercase tracking-wider text-teal-700">Memory</p>
      <h1 className="mt-2 text-3xl font-extrabold text-slate-900">Search preferences</h1>
      <p className="mt-2 text-slate-600">Preferences are applied to future agent searches.</p>
      <form className="mt-8 space-y-5 rounded-3xl border border-slate-200 bg-white p-6 shadow-sm" onSubmit={savePreferences}>
        <label className="block text-sm font-semibold text-slate-700">Preferred area
          <input value={preferredArea} onChange={(event) => setPreferredArea(event.target.value)} className="mt-2 w-full rounded-xl border border-slate-300 px-4 py-3" />
        </label>
        <label className="block text-sm font-semibold text-slate-700">Monthly budget (₹)
          <input value={budget} onChange={(event) => setBudget(event.target.value)} className="mt-2 w-full rounded-xl border border-slate-300 px-4 py-3" inputMode="numeric" />
        </label>
        <label className="block text-sm font-semibold text-slate-700">Gender preference
          <select value={gender} onChange={(event) => setGender(event.target.value)} className="mt-2 w-full rounded-xl border border-slate-300 px-4 py-3">
            <option value="female">Female</option><option value="male">Male</option><option value="any">Any</option>
          </select>
        </label>
        <button type="submit" className="rounded-xl bg-teal-700 px-5 py-3 font-bold text-white">Save preferences</button>
        {saved && <p className="text-sm font-semibold text-emerald-700" role="status">Preferences saved on this device.</p>}
      </form>
    </main>
  )
}
