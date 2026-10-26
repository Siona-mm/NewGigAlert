import { useState } from 'react'
import Window from './components/Window'
import CompanyList from './components/CompanyList'
import AddCompany from './components/AddCompany'
import ActivityLog from './components/ActivityLog'

export default function App() {

    const [activeTab, setActiveTab] = useState('companies')
  return (
    <div className="min-h-dvh flex justify-center sm:items-center sm:p-6">
      <Window title="NewGigAlert">
        <div className="flex gap-1 pl-1 z-10">
            <button onClick={() => setActiveTab('companies')} className={`tab-btn ${activeTab === 'companies' ? 'active' : ''}`}>Companies</button>
            <button onClick={() => setActiveTab('add')} className={`tab-btn ${activeTab === 'add' ? 'active' : ''}`}>Add Company</button>
            <button onClick={() => setActiveTab('log')} className={`tab-btn ${activeTab === 'log' ? 'active' : ''}`}>Activity Log</button>
        </div>

        <div className="outer-panel-border bg-[#bfbfbf] p-4 flex-1 -mt-[2px]">
            {activeTab === 'companies'&& <CompanyList/>}
            {activeTab === 'add' && <AddCompany onAdded={() => setActiveTab('companies')} />}
            {activeTab === 'log' && <ActivityLog />}
        </div>
      </Window>
    </div>
  )
}