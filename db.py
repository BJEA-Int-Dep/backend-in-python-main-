import pymysql
from flask import current_app as app

def get_conn():
    try:
        conn = pymysql.connect(
            host='localhost',
            user='bjea',
            password='QkpFQS1ERVY=',
            database='Alumni_Connect',
            charset='utf8mb4',
            cursorclass=pymysql.cursors.DictCursor
        )
        app.logger.debug("Database connection established")
        return conn
    except pymysql.Error as e:
        app.logger.error(f"Database connection failed: {str(e)}", exc_info=True)
        raise