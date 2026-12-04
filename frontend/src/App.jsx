import { useState } from 'react'
import Window from './components/Window'
import CompanyList from './components/CompanyList'
import AddCompany from './components/AddCompany'
import ActivityLog from './components/ActivityLog'
import CompanyDetails from './components/CompanyDetails'
import ManualScrape from './components/ManualScrape'
import { playUiSound } from './utils/uiSounds'

export default function App() {

    const [activeTab, setActiveTab] = useState('companies')
    const [selectedCompany, setSelectedCompany] = useState(null)
  return (
    <div
      className="min-h-dvh flex justify-center sm:items-center sm:p-6"
      onClickCapture={event => {
        const button = event.target.closest('button:not(:disabled)')
        if (button && !button.classList.contains('tab-btn')) playUiSound('click.wav')
      }}
    >
      <Window title={selectedCompany ? `${selectedCompany.name} Jobs` : 'NewGigAlert'}>
        {!selectedCompany && <div className="flex gap-1 pl-1 z-10">
            <button onClick={() => setActiveTab('companies')} className={`tab-btn ${activeTab === 'companies' ? 'active' : ''}`}>Companies</button>
            <button onClick={() => setActiveTab('add')} className={`tab-btn ${activeTab === 'add' ? 'active' : ''}`}>Add Company</button>
            <button onClick={() => setActiveTab('scrape')} className={`tab-btn ${activeTab === 'scrape' ? 'active' : ''}`}>Scrape</button>
            <button onClick={() => setActiveTab('log')} className={`tab-btn ${activeTab === 'log' ? 'active' : ''}`}>Activity Log</button>
        </div>}

        <div className="outer-panel-border bg-[#bfbfbf] p-4 flex-1 min-h-0 min-w-0 flex flex-col overflow-hidden -mt-[2px]">
            {selectedCompany && (
              <CompanyDetails company={selectedCompany} onBack={() => setSelectedCompany(null)} />
            )}
            {!selectedCompany && activeTab === 'companies' && <CompanyList onView={setSelectedCompany} />}
            {!selectedCompany && activeTab === 'add' && <AddCompany onAdded={() => setActiveTab('companies')} />}
            {!selectedCompany && activeTab === 'scrape' && <ManualScrape />}
            {!selectedCompany && activeTab === 'log' && <ActivityLog />}
        </div>
      </Window>
    </div>
  )
}
