const roundNames = [
    'TOP48', 'TOP32', 'TOP16', 'TOP8', 'TOP4', 'FINAL', 'THIRD'
]

const labels = {
    FINAL: 'Finalas',
    THIRD: 'Dėl 3 vietos',
    TOP4: 'TOP4'
}

const columnWidth = 250
const cardWidth = 210

// Porinių važiavimų medžio atvaizdavimas
export default function Bracket({ battles }) {
    if (!battles.length) return null

    const rounds = roundNames.filter(round =>
        !['TOP48', 'THIRD'].includes(round) ||
        battles.some(battle => battle.round_name === round)
    ).map(round => ({
        name: round,
        matches: battles.filter(battle => battle.round_name === round)
            .sort((a, b) => a.match_number - b.match_number)
    }))

    const height = Math.max(
        1, ...rounds.map(round => round.matches.length)
    ) * 80

    const width = rounds.length * columnWidth

    const positions = rounds.map((round, column) =>
        round.matches.map((match, index) => ({
            ...match,
            x: column * columnWidth,
            y: (index + 0.5) * height / round.matches.length
        }))
    )

    const lines = []

    for (let i = 0; i < rounds.length - 1; i++) {
        if (rounds[i + 1].name === 'THIRD') continue

        for (const match of positions[i]) {
            if (match.winner_driver_id == null) continue

            const next = positions[i + 1].filter(item =>
                item.first_driver_id === match.winner_driver_id ||
                item.second_driver_id === match.winner_driver_id
            )

            if (next.length !== 1) continue

            const x1 = match.x + cardWidth
            const x2 = next[0].x
            const middle = (x1 + x2) / 2

            lines.push(
                `M ${x1} ${match.y} H ${middle} V ${next[0].y} H ${x2}`
            )
        }
    }

    return (
        <div className="bracket-scroll">
            <div className="bracket-head" style={{ width }}>
                {rounds.map(round => (
                    <div key={round.name} style={{ width: columnWidth }}>
                        {labels[round.name] || round.name}
                    </div>
                ))}
            </div>

            <div className="bracket" style={{ width, height }}>
                <svg width={width} height={height} aria-hidden="true">
                    {lines.map((line, index) => (
                        <path key={index}
                              d={line}
                              fill="none"
                              stroke="#9aa7b8"
                              strokeWidth="2" />
                    ))}
                </svg>

                {positions.flat().map(match => (
                    <div key={match.round_name + match.match_number}
                         className="match"
                         style={{
                             left: match.x,
                             top: match.y - 33,
                             width: cardWidth
                         }}>
                        <small>Dvikova {match.match_number}</small>

                        <div className={
                            match.winner_driver_id === match.first_driver_id
                                ? 'winner' : ''
                        } title={match.first_driver}>
                            {match.first_driver}
                        </div>

                        <div className={
                            match.second_driver_id != null &&
                            match.winner_driver_id === match.second_driver_id
                                ? 'winner' : ''
                        } title={match.second_driver || ''}>
                            {match.second_driver || 'Nėra varžovo'}
                        </div>
                    </div>
                ))}

                {rounds.map((round, index) => !round.matches.length && (
                    <p key={round.name}
                       className="empty-round"
                       style={{
                           left: index * columnWidth,
                           top: height / 2 - 20
                       }}>
                        Nėra duomenų
                    </p>
                ))}
            </div>
        </div>
    )
}