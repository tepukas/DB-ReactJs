from contextlib import closing
import re

import pyodbc
from flask import Blueprint, jsonify, request, session
from werkzeug.security import generate_password_hash, check_password_hash


def create_accounts(query, connection_string):
    accounts = Blueprint('accounts', __name__)

    # Duomenų įrašymas į duomenų bazę
    def execute(sql, *params):
        with closing(pyodbc.connect(connection_string)) as connection:
            cursor = connection.cursor()
            cursor.execute(sql, *params)
            affected = cursor.rowcount
            connection.commit()
            return affected

    def get_body():
        data = request.get_json(silent=True)
        return data if isinstance(data, dict) else {}

    def get_name():
        name = get_body().get('full_name', '')
        return name.strip() if isinstance(name, str) else ''

    @accounts.post('/api/register')
    def register():
        data = get_body()
        username = data.get('username', '')
        password = data.get('password', '')

        if not isinstance(username, str) or not isinstance(password, str):
            return jsonify({'error': 'Neteisingi duomenys'}), 400

        username = username.strip().lower()

        if not re.fullmatch(r'[a-z0-9_]{3,30}', username):
            return jsonify({
                'error': 'Naudotojo vardą turi sudaryti 3–30 raidžių, skaičių arba _'
            }), 400

        if not 8 <= len(password) <= 128:
            return jsonify({
                'error': 'Slaptažodį turi sudaryti 8–128 simboliai'
            }), 400

        try:
            execute(
                'INSERT INTO AppUsers (username, password_hash) VALUES (?, ?)',
                username, generate_password_hash(password)
            )
        except pyodbc.IntegrityError:
            return jsonify({'error': 'Toks naudotojas jau egzistuoja'}), 409

        return jsonify({'message': 'Registracija sėkminga'}), 201

    @accounts.post('/api/login')
    def login():
        data = get_body()
        username = data.get('username', '')
        password = data.get('password', '')

        if not isinstance(username, str) or not isinstance(password, str):
            return jsonify({'error': 'Neteisingi prisijungimo duomenys'}), 401

        if len(password) > 128:
            return jsonify({'error': 'Neteisingi prisijungimo duomenys'}), 401

        users = query(
            'SELECT * FROM AppUsers WHERE username = ?',
            username.strip().lower()
        )

        if not users or not check_password_hash(
                users[0]['password_hash'], password
        ):
            return jsonify({'error': 'Neteisingi prisijungimo duomenys'}), 401

        user = {
            'user_id': users[0]['user_id'],
            'username': users[0]['username']
        }

        session.clear()
        session['user'] = user

        return jsonify(user)

    @accounts.get('/api/me')
    def me():
        return jsonify(session.get('user'))

    @accounts.post('/api/logout')
    def logout():
        session.clear()
        return jsonify({'message': 'Sėkmingai atsijungta'})

    # Vairuotojų sąrašo gavimas
    @accounts.get('/api/drivers')
    def drivers():
        return jsonify(query(
            'SELECT driver_id, full_name FROM Drivers ORDER BY full_name'
        ))

    # Naujo vairuotojo pridėjimas
    @accounts.post('/api/drivers')
    def create_driver():
        if not session.get('user'):
            return jsonify({'error': 'Pirmiausia prisijunkite'}), 401

        name = get_name()

        if not 1 <= len(name) <= 150:
            return jsonify({'error': 'Įveskite vairuotojo vardą ir pavardę'}), 400

        execute(
            '''
            INSERT INTO Drivers (driver_id, full_name)
            SELECT COALESCE(MAX(driver_id), 0) + 1, ?
            FROM Drivers WITH (UPDLOCK, HOLDLOCK)
            ''',
            name
        )

        return jsonify({'message': 'Vairuotojas pridėtas'}), 201

    # Vairuotojo duomenų redagavimas
    @accounts.put('/api/drivers/<int:driver_id>')
    def update_driver(driver_id):
        if not session.get('user'):
            return jsonify({'error': 'Pirmiausia prisijunkite'}), 401

        name = get_name()

        if not 1 <= len(name) <= 150:
            return jsonify({'error': 'Įveskite vairuotojo vardą ir pavardę'}), 400

        affected = execute(
            'UPDATE Drivers SET full_name = ? WHERE driver_id = ?',
            name, driver_id
        )

        if affected == 0:
            return jsonify({'error': 'Vairuotojas nerastas'}), 404

        return jsonify({'message': 'Vairuotojo duomenys atnaujinti'})

    # Vairuotojo pašalinimas
    @accounts.delete('/api/drivers/<int:driver_id>')
    def delete_driver(driver_id):
        if not session.get('user'):
            return jsonify({'error': 'Pirmiausia prisijunkite'}), 401

        try:
            affected = execute(
                'DELETE FROM Drivers WHERE driver_id = ?',
                driver_id
            )
        except pyodbc.IntegrityError:
            return jsonify({
                'error': 'Negalima pašalinti vairuotojo, turinčio varžybų rezultatų'
            }), 409

        if affected == 0:
            return jsonify({'error': 'Vairuotojas nerastas'}), 404

        return jsonify({'message': 'Vairuotojas pašalintas'})

    return accounts