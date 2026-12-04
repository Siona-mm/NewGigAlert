import { useEffect, useState } from 'react'

export default function CompanyList({ onView }) {
  const [companies, setCompanies] = useState([])

  useEffect(() => {
    fetch('http://localhost:8000/companies')
      .then(response => response.json())
      .then(setCompanies)
      .catch(() => setCompanies([]))
  }, [])

  if (companies.length === 0) {
    return <p className="text-xs text-[#333]">No companies added yet.</p>
  }

  return (
    <div className="flex flex-col gap-2.5 overflow-y-auto">
      {companies.map(company => (
        <div
          key={company.id}
          className="bg-[#f0f0f0] border border-[#777777] p-2.5 flex items-center justify-between gap-3"
        >
          <div className="flex min-w-0 flex-col">
            <span className="font-bold text-xs">{company.name}</span>
            <span className="text-[10px] text-[#555555] break-all">
              {company.ats_platform} • {company.notify_email}
            </span>
          </div>
          <button
            className="retro-bevel-outset px-3 py-2 text-xs shrink-0"
            onClick={() => onView(company)}
          >
            View
          </button>
        </div>
      ))}
    </div>
  )
}
