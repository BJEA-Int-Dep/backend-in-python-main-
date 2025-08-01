from flask import Blueprint, request, jsonify
from db import get_conn

info_access_bp = Blueprint('info_access', __name__)

@info_access_bp.route('/info_access', methods=['GET'])
def access_all_registered_alumni():
    
    page = int(request.args.get('page', 1))  # 当前页码，默认第1页
    per_page = int(request.args.get('per_page', 10))  # 每页显示多少个，默认10
    
    offset = (page - 1) * per_page
    
    connection = get_conn()
    cursor = connection.cursor(dictionary=True)
    
    cursor.execute('SELECT COUNT(*) as total FROM registered_alumni')
    total = cursor.fetchone()['total']
    
    cursor.execute('''
        SELECT * FROM alumni_info
        ORDER BY graduation_year DESC
        LIMIT %s OFFSET %s
    ''', (per_page, offset))

    alumni = cursor.fetchall()
    connection.close()
    
    return jsonify({
        'total': total,
        'page': page,
        'per_page': per_page,
        'data': alumni
    })
    
@info_access_bp.route('/info_search', methods=['GET'])
def search_registered_alumni_by_item():
    
    keyword = request.args.get('keyword', '')  # 要搜索的关键词
    page = int(request.args.get('page', 1))
    per_page = int(request.args.get('per_page', 10))
    offset = (page - 1) * per_page

    connection = get_conn()
    cursor = connection.cursor(dictionary=True)

    # 用LIKE模糊匹配多个字段
    search_query = f"%{keyword}%"
    cursor.execute('''
        SELECT COUNT(*) as total FROM alumni_info
        WHERE name LIKE %s OR bachelor_university_cn LIKE %s OR workplace LIKE %s
    ''', (search_query, search_query, search_query))
    total = cursor.fetchone()['total']

    cursor.execute('''
        SELECT * FROM alumni_info
        WHERE name LIKE %s OR bachelor_university_cn LIKE %s OR workplace LIKE %s
        ORDER BY bachelor_graduation_year DESC
        LIMIT %s OFFSET %s
    ''', (search_query, search_query, search_query, per_page, offset))

    alumni = cursor.fetchall()
    connection.close()

    return jsonify({
        'total': total,
        'page': page,
        'per_page': per_page,
        'data': alumni
    })