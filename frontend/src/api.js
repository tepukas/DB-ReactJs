import { useEffect, useState } from 'react'

// API užklausos vykdymas
export async function api(path, method = 'GET', body) {
    const options = { method }

    if (body !== undefined) {
        options.headers = { 'Content-Type': 'application/json' }
        options.body = JSON.stringify(body)
    }

    const response = await fetch('/api' + path, options)
    const data = await response.json().catch(() => null)

    if (!response.ok) {
        throw new Error(data?.error || 'Nepavyko įvykdyti užklausos')
    }

    return data
}

// Duomenų gavimas pasikeitus filtrams
export function useData(path) {
    const [state, setState] = useState({
        path: null,
        data: null,
        error: '',
        loading: false
    })

    useEffect(() => {
        let active = true

        if (path) {
            setState({ path, data: null, error: '', loading: true })

            api(path)
                .then(data => {
                    if (active) {
                        setState({ path, data, error: '', loading: false })
                    }
                })
                .catch(error => {
                    if (active) {
                        setState({
                            path,
                            data: null,
                            error: error.message,
                            loading: false
                        })
                    }
                })
        }

        return () => {
            active = false
        }
    }, [path])

    if (state.path !== path) {
        return { data: null, error: '', loading: Boolean(path) }
    }

    return state
}