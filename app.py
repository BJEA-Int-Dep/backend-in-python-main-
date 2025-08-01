from flask import Flask
from flask_cors import CORS
from student_routes import student_bp
from alumni_routes import alumni_bp
import logging
from logging.handlers import RotatingFileHandler
import os
from datetime import datetime

app = Flask(__name__)
CORS(app)

# 创建logs目录如果不存在
if not os.path.exists('logs'):
    os.makedirs('logs')

# 配置日志
log_handler = RotatingFileHandler(
    f'logs/alumni_connect_{datetime.now().strftime("%Y%m%d")}.log',
    maxBytes=1024*1024*10,  # 10MB
    backupCount=10
)
log_handler.setFormatter(logging.Formatter(
    '%(asctime)s %(levelname)s: %(message)s [in %(pathname)s:%(lineno)d]'
))
log_handler.setLevel(logging.INFO)

app.logger.addHandler(log_handler)
app.logger.setLevel(logging.INFO)

# 注册蓝图
app.register_blueprint(student_bp)
app.register_blueprint(alumni_bp)

# 添加请求日志记录
@app.before_request
def before_request():
    app.logger.info(
        f"Request: {request.method} {request.path} | IP: {request.remote_addr} | "
        f"Params: {request.args.to_dict()} | JSON: {request.json if request.is_json else None}"
    )

@app.after_request
def after_request(response):
    app.logger.info(
        f"Response: {request.method} {request.path} | Status: {response.status_code} | "
        f"Size: {len(response.get_data())} bytes"
    )
    return response

@app.errorhandler(Exception)
def handle_exception(e):
    app.logger.error(f"Unhandled Exception: {str(e)}", exc_info=True)
    return jsonify({"error": "InternalServerError"}), 500

if __name__ == '__main__':
    app.logger.info('Starting Alumni Connect server...')
    app.run(host='0.0.0.0', port=5000)