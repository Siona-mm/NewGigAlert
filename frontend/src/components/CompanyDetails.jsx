import { useEffect, useState } from 'react'

export default function CompanyDetails({ company, onBack }) {
  const [search, setSearch] = useState('')
  const [jobs, setJobs] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  useEffect(() => {
    let cancelled = false
    const timer = setTimeout(async () => {
      setLoading(true)
      setError('')
      try {
        const params = new URLSearchParams()
        if (search.trim()) params.set('search', search.trim())
        const query = params.toString()
        const url = `http://localhost:8000/companies/${company.id}/jobs${query ? `?${query}` : ''}`
        const response = await fetch(url)
        if (!response.ok) throw new Error(`Could not load roles (${response.status})`)
        const data = await response.json()
        if (!cancelled) setJobs(data)
      } catch (fetchError) {
        if (!cancelled) setError(fetchError.message || 'Could not reach the server')
      } finally {
        if (!cancelled) setLoading(false)
      }
    }, search ? 250 : 0)

    return () => {
      cancelled = true
      clearTimeout(timer)
    }
  }, [company.id, search])

  return (
    <section className="fieldset-border p-3 flex flex-col gap-2.5 h-full min-h-0 min-w-0">
      <div className="flex items-start justify-between gap-3 shrink-0">
        <div>
          <h2 className="font-bold text-xs">{company.name}</h2>
          <p className="text-[10px] text-[#555]">{company.ats_platform} • Available roles</p>
        </div>
        <a
          href={company.careers_url}
          target="_blank"
          rel="noreferrer"
          className="text-[10px] underline shrink-0"
        >
          Careers page
        </a>
      </div>

      <label htmlFor="role-search" className="text-[10px] font-bold shrink-0">Search roles</label>
      <div className="retro-bevel-inset px-2 py-1 shrink-0">
        <input
          id="role-search"
          type="search"
          value={search}
          onChange={event => setSearch(event.target.value)}
          placeholder="Search job titles..."
          className="w-full bg-transparent text-[11px] outline-none"
        />
      </div>

      {loading && <p className="text-[10px] shrink-0">Loading roles...</p>}
      {error && <p className="text-[10px] text-red-700 shrink-0 xp-mono">{error}</p>}

      <div className="flex-1 min-h-0 min-w-0 overflow-x-hidden overflow-y-auto pr-1" aria-live="polite">
        {!loading && !error && jobs.length === 0 && (
          <p className="text-[10px]">{search ? 'No roles match that search.' : 'No active roles found.'}</p>
        )}
        <div className="flex flex-col gap-1.5">
          {jobs.map(job => (
            <article key={`${job.title}-${job.url}`} className="min-w-0 border border-[#777777] bg-[#f0f0f0] p-2">
              <h3 className="font-bold text-[11px] leading-4">
                {job.url ? (
                  <a href={job.url} target="_blank" rel="noreferrer" className="underline">{job.title}</a>
                ) : job.title}
              </h3>
              <p className="text-[9px] text-[#555]">
                {[job.department, job.location].filter(Boolean).join(' • ') || 'Details not provided'}
              </p>
            </article>
          ))}
        </div>
      </div>

      <div className="flex justify-start shrink-0 pt-1">
        <button type="button" onClick={onBack} className="retro-bevel-outset px-3 py-1.5 text-[10px]">
          Back to Companies
        </button>
      </div>
    </section>
  )
}
