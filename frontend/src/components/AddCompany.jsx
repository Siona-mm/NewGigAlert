import {useState} from "react";
import { playUiSound } from '../utils/uiSounds'

export default function AddCompany({onAdded}){
    const [url, setUrl] = useState('')
    const [email, setEmail] = useState('')

    const [loading, setLoading] = useState(false)
    const [error, setError] = useState('')

    async function handleAdd(){
        setLoading(true)
        setError('')

        try{
            const res = await fetch('http://localhost:8000/companies', {
                method: 'POST',
                headers: { 'Content-type': 'application/json'},
                body: JSON.stringify({careers_url: url, notify_email: email}),
            })

            if(!res.ok) {
                const data = await res.json().catch(() => ({}))
                playUiSound('click-error.wav')
                setError(typeof data.detail === 'string' ? data.detail : `Request failed (${res.status})`)
                return
            }

            setUrl('')
            setEmail('')
            onAdded()
        } catch {
            playUiSound('click-error.wav')
            setError('Could not reach the server')
        } finally {
            setLoading(false)
        }
    }

    return(
        <div className="fieldset-border p-3.5 pt-2 relative mt-1 flex flex-col gap-2">
            <div className="xp-group-label absolute -top-3 left-2 bg-[#c0c0c0] px-1 text-xs">Company Area</div>

            <label htmlFor="url" className="text-xs mt-3">Careers Page URL</label>
            <div className="retro-bevel-inset px-2 py-1">
                <input
                id="url"
                type="text"
                value={url}
                onChange={e => setUrl(e.target.value)}
                placeholder="https://..."
                className="w-full bg-transparent text-xs outline-none xp-mono"
                />
            </div>

            <label htmlFor="email" className="text-xs">Notify email</label>
            <div className="retro-bevel-inset px-2 py-1">
                <input
                id="email"
                type="email"
                value={email}
                onChange={e => setEmail(e.target.value)}
                placeholder="example@mail.com"
                className="w-full bg-transparent text-xs outline-none"
                />
            </div>

            {error && <p className="text-xs text-red-700 xp-mono">{error}</p>}

            <div className="pt-6 flex justify-end gap-2">
            <button
                onClick={() => { setUrl(''); setEmail('') }}
                className="retro-bevel-outset px-4 py-2 text-xs"
            >
                Clear
            </button>
            <button
                onClick={handleAdd}
                disabled={loading}
                className="retro-bevel-outset px-4 py-2 text-xs"
            >
                {loading ? 'Adding...' : 'Add'}
            </button>
            </div>
        </div>
    )
}
