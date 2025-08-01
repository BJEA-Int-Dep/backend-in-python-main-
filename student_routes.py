from flask import Blueprint, request, jsonify
from db import get_conn
from utils import hash_password, check_password

student_bp = Blueprint('student', __name__)

@student_bp.route('/register/student', methods=['POST'])
def register_student():
    data = request.json
    student_id = data.get('student_id')
    name = data.get('name')
    password = data.get('password')

    if not all([student_id, name, password]):
        return jsonify({'error': 'MissingInfo'}), 400

    conn = get_conn()
    try:
        with conn.cursor() as cursor:
            cursor.execute("SELECT * FROM student_verification WHERE student_id = %s AND name = %s", (student_id, name))
            if not cursor.fetchone():
                return jsonify({'error': 'FailToVerify'}), 403

            cursor.execute("SELECT * FROM registered_students WHERE student_id = %s", (student_id,))
            if cursor.fetchone():
                return jsonify({'error': 'Registered'}), 409

            hashed = hash_password(password)
            cursor.execute("INSERT INTO registered_students (student_id, name, password) VALUES (%s, %s, %s)", (student_id, name, hashed))
        conn.commit()
        return jsonify({'message': 'Success'})
    finally:
        conn.close()

@student_bp.route('/login/student', methods=['POST'])
def login_student():
    data = request.json
    student_id = data.get('student_id')
    password = data.get('password')

    if not all([student_id, password]):
        return jsonify({'error': 'MissingInfo'}), 400

    conn = get_conn()
    try:
        with conn.cursor() as cursor:
            cursor.execute("SELECT * FROM registered_students WHERE student_id = %s", (student_id,))
            user = cursor.fetchone()
            if not user:
                return jsonify({'error': 'UserNotExist'}), 404
            if not check_password(password, user['password']):
                return jsonify({'error': 'WrongPassword'}), 401
        return jsonify({'message': 'Success', 'name': user['name']})
    finally:
        conn.close()
