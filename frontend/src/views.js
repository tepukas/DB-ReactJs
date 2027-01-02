const name = ['full_name', 'Vairuotojas']
const team = ['team_name', 'Komanda']
const league = ['league_code', 'Lyga']
const stage = ['stage_number', 'Etapas']
const location = ['location', 'Vieta']
const seasonPosition = ['season_position', 'Vieta']
const points = ['published_points', 'Oficialūs taškai']
const qualification = ['qualification_position', 'Kvalifikacijos vieta']
const stagePosition = ['stage_position', 'Etapo vieta']
const stagePoints = ['published_stage_points', 'Etapo protokolo taškai']
const annualStagePoints = ['season_stage_points', 'Metinės įskaitos etapo taškai']
const annualStagePosition = ['season_stage_position', 'Metinės įskaitos etapo vieta']

export const views = {
    season: {
        label: 'Sezono įskaita',
        filters: ['year', 'league'],
        path: f => `/season/${f.year}/${f.league}`,
        columns: [seasonPosition, name, team, points]
    },
    podium: {
        label: 'Sezono TOP3',
        filters: ['year'],
        path: f => `/podium/${f.year}`,
        columns: [league, seasonPosition, name, team, points]
    },
    stages: {
        label: 'Etapai',
        filters: ['year', 'league'],
        path: f => `/stages/${f.year}/${f.league}`,
        columns: [
            stage, location,
            ['start_date', 'Pradžia'],
            ['end_date', 'Pabaiga'],
            ['organizer_name', 'Organizatorius'],
            ['result_status', 'Rezultatų būsena']
        ]
    },
    stageDrivers: {
        label: 'Etapo rezultatai',
        filters: ['year', 'league', 'stage'],
        path: f => `/stage/${f.year}/${f.league}/${f.stage}/drivers`,
        columns: [
            name, team, ['start_number', 'Numeris'],
            ['qualification_run1', '1 važiavimas'],
            ['qualification_run2', '2 važiavimas'],
            ['best_score', 'Geriausias įvertinimas'],
            qualification,
            ['calculated_qualification_position', 'Apsk. kvalifikacijos vieta'],
            ['qualification_points', 'Kvalifikacijos taškai'],
            ['battle_position_from', 'Dvikovų vieta nuo'],
            ['battle_position_to', 'Dvikovų vieta iki'],
            ['battle_points', 'Dvikovų taškai'],
            stagePosition, stagePoints, annualStagePosition, annualStagePoints
        ]
    },
    battles: {
        label: 'Dvikovos',
        filters: ['year', 'league', 'stage'],
        path: f => `/stage/${f.year}/${f.league}/${f.stage}/battles`,
        columns: [
            ['round_name', 'Raundas'],
            ['match_number', 'Dvikova'],
            ['first_driver', 'Pirmas vairuotojas'],
            ['second_driver', 'Antras vairuotojas'],
            ['winner', 'Laimėtojas']
        ]
    },
    participation: {
        label: 'Dalyvių statistika',
        filters: ['year'],
        path: f => `/participation/${f.year}`,
        columns: [
            league, stage, location,
            ['qualification_participants', 'Kvalifikacijos dalyviai'],
            ['battle_participants', 'Dvikovų dalyviai']
        ]
    },
    wins: {
        label: 'Etapų lyderiai',
        filters: ['fromYear', 'toYear'],
        path: f => `/wins/${f.fromYear}/${f.toYear}`,
        columns: [league, name, ['wins', 'Pergalės']]
    },
    multiLeague: {
        label: 'Kelios lygos',
        filters: ['year'],
        path: f => `/multi-league/${f.year}`,
        columns: [name, ['league_count', 'Lygų skaičius']]
    },
    history: {
        label: 'Vairuotojo istorija',
        filters: ['driver'],
        path: f => `/drivers/${f.driver}`,
        columns: [
            name, ['season_year', 'Sezonas'], league, stage,
            location, team, qualification, stagePosition, stagePoints, annualStagePosition, annualStagePoints
        ]
    },
    calculatedStage: {
        label: 'Etapo taškų skaičiavimas',
        filters: ['year', 'league', 'stage'],
        path: f => `/stage/${f.year}/${f.league}/${f.stage}/points`,
        columns: [
            name, qualification,
            ['calculated_qualification_position', 'Apsk. kvalifikacijos vieta'],
            ['battle_position_from', 'Dvikovų vieta'],
            ['calculated_qualification_points', 'Apsk. kvalifikacijos taškai'],
            ['calculated_battle_points', 'Apsk. dvikovų taškai'],
            ['calculated_stage_points', 'Apsk. etapo taškai'],
            stagePoints, annualStagePoints, ['difference', 'Skirtumas nuo etapo protokolo']
        ]
    },
    calculatedSeason: {
        label: 'Sezono taškų skaičiavimas',
        filters: ['year', 'league'],
        path: f => `/season/${f.year}/${f.league}/calculated`,
        columns: [
            name, ['published_position', 'Oficiali vieta'], points,
            ['calculated_position', 'Apsk. vieta'],
            ['calculated_points', 'Apsk. taškai'],
            ['difference', 'Taškų skirtumas'],
            ['rank_status', 'Rikiavimo pastaba']
        ]
    }
}
