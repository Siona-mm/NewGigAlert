import { useState, useEffect } from 'react'

const STATUS_STYLES = {
  success: 'text-green-800',
  blocked: 'text-yellow-800',
  error: 'text-red-700',
}

function formatTime(iso) {
  const withZone = /Z|[+-]\d\d:?\d\d$/.test(iso) ? iso : iso + 'Z'
  return new Date(withZone).toLocaleString()
}

export default function ActivityLog() {
  const [runs, setRuns] = useState([])
  const [names, setNames] = useState({})
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  useEffect(() => {
    async function load() {
      try {
        const [runsRes, companiesRes] = await Promise.all([
          fetch('http://localhost:8000/scrape_runs'),
          fetch('http://localhost:8000/companies'),
        ])
        if (!runsRes.ok || !companiesRes.ok) throw new Error('bad response')

        const runsData = await runsRes.json()
        const companiesData = await companiesRes.json()

        setRuns(runsData)
        setNames(Object.fromEntries(companiesData.map(c => [c.id, c.name])))
      } catch {
        setError('Could not load activity')
      } finally {
        setLoading(false)
      }
    }
    load()
  }, [])

  const newestFirst = [...runs]
    .sort((a, b) => b.started_at.localeCompare(a.started_at))
    .slice(0, 50)

  return (
    <div className="flex flex-1 min-h-0 min-w-0 flex-col gap-2 overflow-x-hidden overflow-y-auto">
      {loading && <p className="text-xs">Loading...</p>}
      {error && <p className="text-xs text-red-700">{error}</p>}
      {!loading && !error && runs.length === 0 && (
        <p className="text-xs">No scrapes yet</p>
      )}

      {newestFirst.map(run => (
        <div key={run.id} className="retro-bevel-inset min-w-0 shrink-0 p-2 text-xs flex flex-col gap-0.5">
          <div className="flex min-w-0 justify-between gap-2">
            <span className="font-bold">
              {names[run.company_id] ?? `Company #${run.company_id}`}
            </span>
            <span className={`font-bold ${STATUS_STYLES[run.status] ?? ''}`}>
              {run.status}
            </span>
          </div>
          <span className="text-[10px] text-[#555555]">{formatTime(run.started_at)}</span>
          {run.status === 'success' && (
            <span className="text-[10px]">
              {run.jobs_found} found • {run.new_jobs} new
            </span>
          )}
          {run.error_message && (
            <span className="min-w-0 whitespace-normal break-all text-[10px] text-red-700">{run.error_message}</span>
          )}
        </div>
      ))}
    </div>
  )
}
