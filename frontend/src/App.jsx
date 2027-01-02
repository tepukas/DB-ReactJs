import { useState } from 'react'
import { useData } from './api.js'
import { useAuth, AuthForm } from './AuthContext.jsx'
import Drivers from './Drivers.jsx'
import Bracket from './Bracket.jsx'
import { views } from './views.js'

// Pasirinkimo lauko atvaizdavimas
function Select({ label, value, options, onChange }) {
    return (
        <label>
            {label}
            <select value={value ?? ''} onChange={e => onChange(e.target.value)}>
                {!options.length && <option value="">Nėra duomenų</option>}
                {options.map(option => (
                    <option key={option.value} value={option.value}>
                        {option.label}
                    </option>
                ))}
            </select>
        </label>
    )
}

// Rezultatų atvaizdavimas
function Results({ view, path, bracket, onHistory }) {
    const { data, error, loading } = useData(path)
    const [search, setSearch] = useState('')

    if (loading) return <p>Kraunama</p>
    if (error) return <p className="error">{error}</p>
    if (!path) return <p>Pasirinkite duomenis</p>

    const rows = data || []
    const filtered = rows.filter(row =>
        view.columns.some(([key]) =>
            String(row[key] ?? '').toLowerCase().includes(search.toLowerCase())
        )
    )

    return (
        <>
            {!rows.length ? <p>Nėra duomenų</p> : (
                <>
                    {bracket && (
                        <>
                            <h3>Varžybų medis</h3>
                            <Bracket battles={rows} />
                        </>
                    )}

                    <label>
                        Paieška lentelėje
                        <input value={search}
                               onChange={e => setSearch(e.target.value)}
                               placeholder="Ieškoti rezultatų" />
                    </label>

                    <p className="muted">Įrašų: {filtered.length} · Brūkšnys – trūksta duomenų arba reikšmė netaikoma</p>

                    <div className="table-scroll">
                        <table>
                            <thead>
                            <tr>
                                {view.columns.map(([key, label]) => (
                                    <th key={key}>{label}</th>
                                ))}
                            </tr>
                            </thead>

                            <tbody>
                            {filtered.map((row, index) => (
                                <tr key={index}>
                                    {view.columns.map(([key]) => (
                                        <td key={key}>
                                            {key === 'full_name' && row.driver_id != null ? (
                                                <button className="link"
                                                        onClick={() => onHistory(row.driver_id)}>
                                                    {row[key]}
                                                </button>
                                            ) : (row[key] ?? '–')}
                                        </td>
                                    ))}
                                </tr>
                            ))}
                            </tbody>
                        </table>

                        {!filtered.length && <p>Nerasta rezultatų</p>}
                    </div>
                </>
            )}
        </>
    )
}

export default function App() {
    const { user } = useAuth()

    const [page, setPage] = useState('season')
    const [year, setYear] = useState('2023')
    const [league, setLeague] = useState('PRO')
    const [stage, setStage] = useState('')
    const [fromYear, setFromYear] = useState('2020')
    const [toYear, setToYear] = useState('2026')
    const [driver, setDriver] = useState('')

    const view = views[page]
    const needs = view?.filters || []

    const filters = useData('/filters')

    const stages = useData(
        needs.includes('stage') ? `/stages/${year}/${league}` : null
    )

    const drivers = useData(
        needs.includes('driver') ? '/drivers' : null
    )

    const years = (filters.data?.years || []).map(row => ({
        value: String(row.season_year),
        label: row.season_year
    }))

    const leagues = (filters.data?.leagues || []).map(row => ({
        value: row.league_code,
        label: row.league_code
    }))

    const stageOptions = (stages.data || []).map(row => ({
        value: String(row.stage_number),
        label: row.stage_number + ' etapas' +
            (row.location ? ' – ' + row.location : '')
    }))

    const driverOptions = (drivers.data || []).map(row => ({
        value: String(row.driver_id),
        label: row.full_name + ' (#' + row.driver_id + ')'
    }))

    const selectedStage = stageOptions.some(option => option.value === stage)
        ? stage : stageOptions[0]?.value

    const selectedDriver = driverOptions.some(option => option.value === driver)
        ? driver : driverOptions[0]?.value

    const invalidRange = needs.includes('fromYear') &&
        Number(fromYear) > Number(toYear)

    const values = {
        year,
        league,
        stage: selectedStage,
        fromYear,
        toYear,
        driver: selectedDriver
    }

    const path = view && filters.data && !invalidRange &&
    needs.every(key => values[key]) ? view.path(values) : null

    function openHistory(id) {
        setDriver(String(id))
        setPage('history')
    }

    return (
        <>
            <header>
                <div className="header-inner">
                    <div>
                        <h1>DriftLT</h1>
                        <p>Lietuvos drifto čempionato rezultatai</p>
                    </div>

                    <button className="secondary"
                            onClick={() => setPage('account')}>
                        {user ? user.username : 'Prisijungti'}
                    </button>
                </div>
            </header>

            <main className="layout">
                <nav>
                    {Object.entries(views).map(([key, item]) => (
                        <button key={key}
                                className={page === key ? 'active' : ''}
                                onClick={() => setPage(key)}>
                            {item.label}
                        </button>
                    ))}

                    <button className={page === 'drivers' ? 'active' : ''}
                            onClick={() => setPage('drivers')}>
                        Vairuotojai
                    </button>
                </nav>

                <div className="content">
                    {page === 'account' ? <AuthForm /> : page === 'drivers' ? (
                        <Drivers onHistory={openHistory} />
                    ) : (
                        <section className="panel">
                            <h2>{view.label}</h2>

                            <div className="filters">
                                {needs.includes('year') && (
                                    <Select label="Sezonas"
                                            value={year}
                                            options={years}
                                            onChange={value => {
                                                setYear(value)
                                                setStage('')
                                            }} />
                                )}

                                {needs.includes('league') && (
                                    <Select label="Lyga"
                                            value={league}
                                            options={leagues}
                                            onChange={value => {
                                                setLeague(value)
                                                setStage('')
                                            }} />
                                )}

                                {needs.includes('stage') && (
                                    <Select label="Etapas"
                                            value={selectedStage}
                                            options={stageOptions}
                                            onChange={setStage} />
                                )}

                                {needs.includes('fromYear') && (
                                    <Select label="Nuo metų"
                                            value={fromYear}
                                            options={years}
                                            onChange={setFromYear} />
                                )}

                                {needs.includes('toYear') && (
                                    <Select label="Iki metų"
                                            value={toYear}
                                            options={years}
                                            onChange={setToYear} />
                                )}

                                {needs.includes('driver') && (
                                    <Select label="Vairuotojas"
                                            value={selectedDriver}
                                            options={driverOptions}
                                            onChange={setDriver} />
                                )}
                            </div>

                            {invalidRange ? (
                                <p className="error">Neteisingas metų intervalas</p>
                            ) : filters.error || stages.error || drivers.error ? (
                                <p className="error">
                                    {filters.error || stages.error || drivers.error}
                                </p>
                            ) : filters.loading || stages.loading || drivers.loading ? (
                                <p>Kraunama</p>
                            ) : (needs.includes('stage') && !stageOptions.length) ||
                                (needs.includes('driver') && !driverOptions.length) ? (
                                <p>Nėra duomenų</p>
                            ) : (
                                <Results key={page}
                                         view={view}
                                         path={path}
                                         bracket={page === 'battles'}
                                         onHistory={openHistory} />
                            )}
                        </section>
                    )}
                </div>
            </main>
        </>
    )
}
