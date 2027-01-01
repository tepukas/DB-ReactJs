import { createContext, useContext, useEffect, useState } from 'react'
import { api } from './api.js'

const AuthContext = createContext(null)

export function AuthProvider({ children }) {
    const [user, setUser] = useState(null)
    const [loading, setLoading] = useState(true)

    useEffect(() => {
        api('/me')
            .then(setUser)
            .catch(() => setUser(null))
            .finally(() => setLoading(false))
    }, [])

    async function login(username, password) {
        setUser(await api('/login', 'POST', { username, password }))
    }

    async function logout() {
        await api('/logout', 'POST')
        setUser(null)
    }

    return (
        <AuthContext.Provider value={{ user, loading, login, logout }}>
            {children}
        </AuthContext.Provider>
    )
}

export function useAuth() {
    return useContext(AuthContext)
}

export function AuthForm() {
    const { user, loading, login, logout } = useAuth()
    const [register, setRegister] = useState(false)
    const [username, setUsername] = useState('')
    const [password, setPassword] = useState('')
    const [message, setMessage] = useState('')
    const [error, setError] = useState('')
    const [busy, setBusy] = useState(false)

    async function submit(event) {
        event.preventDefault()
        setMessage('')
        setError('')
        setBusy(true)

        try {
            if (register) {
                await api('/register', 'POST', { username, password })
                setRegister(false)
                setMessage('Registracija sėkminga, galite prisijungti')
            } else {
                await login(username, password)
            }
            setPassword('')
        } catch (error) {
            setError(error.message)
        } finally {
            setBusy(false)
        }
    }

    async function signOut() {
        setError('')
        setMessage('')
        try {
            await logout()
        } catch (error) {
            setError(error.message)
        }
    }

    if (loading) return <p>Kraunama</p>

    return (
        <section className="panel auth">
            {error && <p className="error">{error}</p>}
            {user ? (
                <>
                    <h2>Mano paskyra</h2>
                    <p>Prisijungta: <strong>{user.username}</strong></p>
                    <p>Dabar galite valdyti vairuotojų sąrašą</p>
                    <button onClick={signOut}>Atsijungti</button>
                </>
            ) : (
                <>
                    <h2>{register ? 'Registracija' : 'Prisijungimas'}</h2>
                    {message && <p className="success">{message}</p>}
                    <form onSubmit={submit}>
                        <label>
                            Naudotojo vardas
                            <input value={username}
                                   onChange={e => setUsername(e.target.value)}
                                   required maxLength={30}
                                   autoComplete="username" />
                        </label>
                        <label>
                            Slaptažodis
                            <input type="password" value={password}
                                   onChange={e => setPassword(e.target.value)}
                                   required maxLength={128}
                                   minLength={register ? 8 : undefined}
                                   autoComplete={register ? 'new-password' : 'current-password'} />
                        </label>
                        <button disabled={busy}>
                            {register ? 'Registruotis' : 'Prisijungti'}
                        </button>
                    </form>
                    <button className="link" disabled={busy} onClick={() => {
                        setRegister(!register)
                        setError('')
                        setMessage('')
                        setPassword('')
                    }}>
                        {register ? 'Jau turite paskyrą?' : 'Sukurti paskyrą'}
                    </button>
                </>
            )}
        </section>
    )
}