import { useEffect, useState } from 'react'
import { playUiSound } from '../utils/uiSounds'

export default function ManualScrape() {
  const [companies, setCompanies] = useState([])
  const [companyId, setCompanyId] = useState('')
  const [loadingCompanies, setLoadingCompanies] = useState(true)
  const [scraping, setScraping] = useState(false)
  const [result, setResult] = useState(null)
  const [error, setError] = useState('')

  useEffect(() => {
    fetch('http://localhost:8000/companies')
      .then(response => {
        if (!response.ok) throw new Error('Could not load companies')
        return response.json()
      })
      .then(data => setCompanies(data))
      .catch(fetchError => setError(fetchError.message || 'Could not reach the server'))
      .finally(() => setLoadingCompanies(false))
  }, [])

  async function runScrape(event) {
    event.preventDefault()
    if (!companyId) return

    setScraping(true)
    setResult(null)
    setError('')
    try {
      const response = await fetch(`http://localhost:8000/companies/${companyId}/scrape`, {
        method: 'POST',
      })
      const data = await response.json().catch(() => ({}))
      if (!response.ok) throw new Error(data.detail || `Scrape failed (${response.status})`)
      setResult(data)
      if (data.status && data.status !== 'success') playUiSound('click-error.wav')
    } catch (scrapeError) {
      playUiSound('click-error.wav')
      setError(scrapeError.message || 'Could not reach the server')
    } finally {
      setScraping(false)
    }
  }

  return (
    <section className="fieldset-border p-3.5 pt-2 relative mt-1 flex flex-col gap-2">
      <div className="xp-group-label absolute -top-3 left-2 bg-[#c0c0c0] px-1 text-xs">Manual Scrape</div>
      <p className="text-xs mt-2">Choose a company to check for new roles now.</p>

      <label htmlFor="scrape-company" className="text-xs mt-1">Company</label>
      <select
        id="scrape-company"
        value={companyId}
        onChange={event => { setCompanyId(event.target.value); setResult(null); setError('') }}
        disabled={loadingCompanies || companies.length === 0}
        className="retro-bevel-inset px-2 py-1 text-xs outline-none"
      >
        <option value="">{loadingCompanies ? 'Loading companies...' : 'Select a company'}</option>
        {companies.map(company => (
          <option key={company.id} value={company.id}>{company.name} ({company.ats_platform})</option>
        ))}
      </select>

      {companies.length === 0 && !loadingCompanies && !error && (
        <p className="text-xs">Add a company before running a scrape.</p>
      )}
      {error && <p className="text-xs text-red-700 xp-mono">{error}</p>}

      {result && (
        <div className="xp-card p-2 text-xs">
          <p className="font-bold">Scrape {result.status}</p>
          {result.jobs_found != null && <p>Roles found: {result.jobs_found}</p>}
          {result.new_jobs != null && <p>New roles: {result.new_jobs}</p>}
          {result.error_message && <p className="text-red-700 xp-mono">{result.error_message}</p>}
          {result.notification_message && (
            <p className={result.email_error ? 'text-red-700' : result.email_sent ? 'text-green-800' : 'text-[#555]'}>
              {result.notification_message}
            </p>
          )}
        </div>
      )}

      <div className="flex justify-end pt-6 gap-2">
        <button
          type="button"
          onClick={runScrape}
          disabled={!companyId || scraping || loadingCompanies}
          className="retro-bevel-outset px-4 py-2 text-xs disabled:opacity-50"
        >
          {scraping ? 'Scraping...' : 'Run Scrape'}
        </button>
      </div>
    </section>
  )
}
