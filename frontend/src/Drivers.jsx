import { useEffect, useState } from 'react'
import { api } from './api.js'
import { useAuth } from './AuthContext.jsx'

export default function Drivers({ onHistory }) {
    const { user } = useAuth()
    const [drivers, setDrivers] = useState([])
    const [loading, setLoading] = useState(true)
    const [search, setSearch] = useState('')
    const [name, setName] = useState('')
    const [editing, setEditing] = useState(null)
    const [error, setError] = useState('')
    const [message, setMessage] = useState('')
    const [busy, setBusy] = useState(false)

    // Vairuotojų sąrašo gavimas
    async function load() {
        setDrivers(await api('/drivers'))
    }

    useEffect(() => {
        load()
            .catch(error => setError(error.message))
            .finally(() => setLoading(false))
    }, [])

    function cancel() {
        setEditing(null)
        setName('')
    }

    // Vairuotojo pridėjimas arba redagavimas
    async function save(event) {
        event.preventDefault()
        setBusy(true)
        setMessage('')
        setError('')

        try {
            const result = await api(
                editing === null ? '/drivers' : '/drivers/' + editing,
                editing === null ? 'POST' : 'PUT',
                { full_name: name }
            )

            cancel()
            setMessage(result.message)
            await load()
        } catch (error) {
            setError(error.message)
        } finally {
            setBusy(false)
        }
    }

    // Vairuotojo pašalinimas
    async function remove(driver) {
        if (!window.confirm('Pašalinti vairuotoją ' + driver.full_name + '?')) return

        setBusy(true)
        setError('')
        setMessage('')

        try {
            const result = await api('/drivers/' + driver.driver_id, 'DELETE')

            if (editing === driver.driver_id) cancel()

            setMessage(result.message)
            await load()
        } catch (error) {
            setError(error.message)
        } finally {
            setBusy(false)
        }
    }

    const filtered = drivers.filter(driver =>
        driver.full_name.toLowerCase().includes(search.toLowerCase())
    )

    return (
        <section className="panel">
            <h2>Vairuotojai</h2>

            {error && <p className="error">{error}</p>}
            {message && <p className="success">{message}</p>}

            {user ? (
                <form className="driver-form" onSubmit={save}>
                    <label>
                        Vardas ir pavardė
                        <input value={name}
                               onChange={e => setName(e.target.value)}
                               maxLength={150} required />
                    </label>
                    <button disabled={busy}>
                        {editing === null ? 'Pridėti vairuotoją' : 'Išsaugoti'}
                    </button>
                    {editing !== null && (
                        <button type="button" className="secondary"
                                onClick={cancel} disabled={busy}>
                            Atšaukti
                        </button>
                    )}
                </form>
            ) : <p>Norėdami tvarkyti vairuotojus, prisijunkite</p>}

            <label>
                Paieška
                <input value={search}
                       onChange={e => setSearch(e.target.value)}
                       placeholder="Vairuotojo vardas arba pavardė" />
            </label>

            {loading ? <p>Kraunama</p> : (
                <div className="table-scroll">
                    <table>
                        <thead>
                        <tr>
                            <th>ID</th>
                            <th>Vairuotojas</th>
                            <th>Istorija</th>
                            {user && <th>Veiksmai</th>}
                        </tr>
                        </thead>
                        <tbody>
                        {filtered.map(driver => (
                            <tr key={driver.driver_id}>
                                <td>{driver.driver_id}</td>
                                <td>{driver.full_name}</td>
                                <td>
                                    <button className="link"
                                            onClick={() => onHistory(driver.driver_id)}>
                                        Peržiūrėti
                                    </button>
                                </td>
                                {user && (
                                    <td className="actions">
                                        <button className="secondary"
                                                disabled={busy}
                                                onClick={() => {
                                                    setEditing(driver.driver_id)
                                                    setName(driver.full_name)
                                                    setError('')
                                                    setMessage('')
                                                    window.scrollTo(0, 0)
                                                }}>
                                            Redaguoti
                                        </button>
                                        <button className="danger"
                                                disabled={busy}
                                                onClick={() => remove(driver)}>
                                            Šalinti
                                        </button>
                                    </td>
                                )}
                            </tr>
                        ))}
                        </tbody>
                    </table>

                    {!filtered.length && <p>Nerasta vairuotojų</p>}
                </div>
            )}
        </section>
    )
}