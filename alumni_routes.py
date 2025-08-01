from flask import Blueprint, request, jsonify
from db import get_conn
from utils import hash_password, check_password
from flask import current_app as app

alumni_bp = Blueprint('alumni', __name__)

@alumni_bp.route('/register/alumni', methods=['POST'])
def register_alumni():
    data = request.json
    app.logger.info(f"Attempting alumni registration for: {data.get('name')}")
    
    name = data.get('name')
    # ... 其他参数获取保持不变 ...

    if not all([name, english_name, gender, graduation_year,
                bachelor_university_en, bachelor_university_cn, bachelor_major_en, bachelor_major_cn,
                bachelor_graduation_year,
                password]) or len(validators) != 3:
        app.logger.warning(f"Missing info for alumni registration: {data}")
        return jsonify({'error': 'MissingInfo'}), 400

    conn = get_conn()
    try:
        with conn.cursor() as cursor:
            # 验证校友是否在验证列表中
            cursor.execute("""
                SELECT 1 FROM alumni_verification
                WHERE name = %s AND graduation_year = %s
            """, (name, graduation_year))
            if not cursor.fetchone():
                app.logger.warning(f"Alumni not in verification list: {name}, {graduation_year}")
                return jsonify({'error': 'SelfNotInVerificationList'}), 403

            # 验证验证人
            format_str = ','.join(['%s'] * 3)
            cursor.execute(f"""
                SELECT COUNT(*) AS match_count FROM alumni_verification
                WHERE graduation_year = %s AND name IN ({format_str})
            """, [graduation_year] + validators)
            if cursor.fetchone()['match_count'] != 3:
                app.logger.warning(f"Validator check failed for: {name}, validators: {validators}")
                return jsonify({'error': 'ValidatorCheckFailed'}), 403
            
            # 检查是否已注册
            cursor.execute(
                "SELECT * FROM alumni_account WHERE name = %s AND graduation_year = %s",
                (name, graduation_year)
            )
            if cursor.fetchone():
                app.logger.warning(f"Alumni already registered: {name}, {graduation_year}")
                return jsonify({'error': 'Registered'}), 409
            
            hashed = hash_password(password)
            
            cursor.execute("""
                INSERT INTO alumni_account (...) VALUES (...)
            """, (...))
            
            app.logger.info(f"Successfully registered alumni: {name}, {graduation_year}")

        conn.commit()
        return jsonify({'message': 'Success'})
            
    except Exception as e:
        app.logger.error(f"Error during alumni registration: {str(e)}", exc_info=True)
        return jsonify({'error': 'InternalServerError'}), 500
    finally:
        conn.close()

@alumni_bp.route('/login/alumni', methods=['POST'])
def login_alumni():
    data = request.json
    name = data.get('name')
    app.logger.info(f"Login attempt for alumni: {name}")

    if not all([name, password]):
        app.logger.warning(f"Missing login info for alumni: {data}")
        return jsonify({'error': 'MissingInfo'}), 400

    conn = get_conn()
    try:
        with conn.cursor() as cursor:
            cursor.execute("SELECT * FROM alumni_account WHERE name = %s", (name,))
            user = cursor.fetchone()
            if not user:
                app.logger.warning(f"Alumni not found: {name}")
                return jsonify({'error': 'UserNotExist'}), 404
            if not check_password(password, user['password']):
                app.logger.warning(f"Wrong password for alumni: {name}")
                return jsonify({'error': 'WrongPassword'}), 401
            
            app.logger.info(f"Successful login for alumni: {name}")
            return jsonify({'message': 'Success', 'name': user['name']})
    except Exception as e:
        app.logger.error(f"Error during alumni login: {str(e)}", exc_info=True)
        return jsonify({'error': 'InternalServerError'}), 500
    finally:
        conn.close()