import { useState, useEffect } from 'react'

export default function CompanyList() {
  const [companies, setCompanies] = useState([])

  useEffect(() => {
    fetch('http://localhost:8000/companies')
      .then(res => res.json())
      .then(data => setCompanies(data))
  }, [])

  return (
    <div className="flex flex-col gap-2.5">
      {companies.map(company => (
        <div
          key={company.id}
          className="bg-[#f0f0f0] border border-[#777777] p-2.5 flex items-center justify-between"
        >
          <div className="flex flex-col">
            <span className="font-bold text-xs">{company.name}</span>
            <span className="text-[10px] text-[#555555]">
              {company.ats_platform} • {company.notify_email}
            </span>
          </div>
          <button className="retro-bevel-outset px-3 py-2 text-xs">View</button>
        </div>
      ))}
    </div>
  )
}