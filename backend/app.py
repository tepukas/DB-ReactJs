from contextlib import closing
from datetime import date
from decimal import Decimal
import os
import secrets

import pyodbc
from flask import Flask, jsonify

if __package__:
    from .accounts import create_accounts
else:
    from accounts import create_accounts


app = Flask(__name__)
app.json.ensure_ascii = False
app.secret_key = os.getenv('DRIFT_SECRET_KEY') or secrets.token_hex(32)
app.config['SESSION_COOKIE_SAMESITE'] = 'Strict'
app.config['SESSION_COOKIE_HTTPONLY'] = True

server = os.getenv('DRIFT_DB_SERVER', 'lpc:localhost')
database = os.getenv('DRIFT_DB_NAME', 'DriftLT')

drivers = pyodbc.drivers()

driver = next((
    item for item in [
    'ODBC Driver 18 for SQL Server',
    'ODBC Driver 17 for SQL Server'
] if item in drivers
), None)

if driver is None:
    raise RuntimeError('Nerastas SQL Server ODBC driver')

connection_string = (
    f'DRIVER={{{driver}}};'
    f'SERVER={server};'
    f'DATABASE={database};'
    'Trusted_Connection=yes;'
    'Encrypt=yes;'
    'TrustServerCertificate=yes;'
)


# Duomenų konvertavimas į JSON formatą
def convert(value):
    if isinstance(value, Decimal):
        return float(value)

    if isinstance(value, date):
        return value.isoformat()

    return value


# SQL užklausos vykdymas
def query(sql, *params):
    with closing(pyodbc.connect(connection_string)) as connection:
        cursor = connection.cursor()
        cursor.execute(sql, *params)

        columns = [column[0] for column in cursor.description]

        return [
            dict(zip(columns, map(convert, row)))
            for row in cursor.fetchall()
        ]


app.register_blueprint(create_accounts(query, connection_string))


@app.get('/api/health')
def health():
    return jsonify(query('SELECT DB_NAME() AS database_name'))


@app.get('/api/filters')
def filters():
    return jsonify({
        'years': query(
            'SELECT season_year FROM Seasons ORDER BY season_year DESC'
        ),
        'leagues': query(
            'SELECT league_code FROM Leagues ORDER BY league_code'
        )
    })


@app.get('/api/stages/<int:year>/<league>')
def stages(year, league):
    return jsonify(query(
        '''
        SELECT s.stage_id, s.stage_number, s.start_date, s.end_date, s.location,
               o.organizer_name,
               CASE
                   WHEN EXISTS (SELECT 1 FROM StageResults r
                                WHERE r.stage_id = s.stage_id AND r.source_url IS NOT NULL)
                       THEN N'Yra etapo protokolų duomenų'
                   WHEN EXISTS (SELECT 1 FROM StageResults r
                                WHERE r.stage_id = s.stage_id AND r.annual_source_url IS NOT NULL)
                       THEN N'Tik metinės suvestinės duomenys'
                   ELSE N'Etapo įvykimas nepatvirtintas'
               END AS result_status
        FROM Stages s
        LEFT JOIN Organizers o ON o.organizer_id = s.organizer_id
        WHERE s.season_year = ? AND s.league_code = ?
        ORDER BY stage_number
        ''',
        year, league
    ))


@app.get('/api/podium/<int:year>')
def podium(year):
    return jsonify(query(
        'EXEC dbo.GetSeasonPodium ?', year
    ))


@app.get('/api/season/<int:year>/<league>')
def season(year, league):
    return jsonify(query(
        'EXEC dbo.GetSeasonResults ?, ?', year, league
    ))


@app.get('/api/stage/<int:year>/<league>/<int:stage>/drivers')
def stage_drivers(year, league, stage):
    return jsonify(query(
        'EXEC dbo.GetStageDrivers ?, ?, ?', year, league, stage
    ))


@app.get('/api/stage/<int:year>/<league>/<int:stage>/battles')
def battles(year, league, stage):
    return jsonify(query(
        'EXEC dbo.GetStageBattles ?, ?, ?', year, league, stage
    ))


@app.get('/api/participation/<int:year>')
def participation(year):
    return jsonify(query(
        'EXEC dbo.GetStageParticipation ?', year
    ))


@app.get('/api/wins/<int:from_year>/<int:to_year>')
def wins(from_year, to_year):
    return jsonify(query(
        'EXEC dbo.GetMostStageWins ?, ?', from_year, to_year
    ))


@app.get('/api/drivers/<int:driver_id>')
def driver_history(driver_id):
    return jsonify(query(
        'EXEC dbo.GetDriverHistory ?', driver_id
    ))


@app.get('/api/multi-league/<int:year>')
def multi_league(year):
    return jsonify(query(
        'EXEC dbo.GetMultiLeagueDrivers ?', year
    ))


@app.get('/api/stage/<int:year>/<league>/<int:stage>/points')
def stage_points(year, league, stage):
    return jsonify(query(
        'EXEC dbo.GetCalculatedStage ?, ?, ?', year, league, stage
    ))


@app.get('/api/season/<int:year>/<league>/calculated')
def calculated_season(year, league):
    return jsonify(query(
        'EXEC dbo.GetCalculatedSeason ?, ?', year, league
    ))


@app.errorhandler(pyodbc.Error)
def database_error(error):
    app.logger.error(error)
    return jsonify({'error': 'Nepavyko atlikti duomenų operacijos'}), 500


if __name__ == '__main__':
    app.run(host='127.0.0.1', port=5000)
