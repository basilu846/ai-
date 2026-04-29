"""检查数据库表"""
import pymysql

connection = pymysql.connect(
    host='localhost',
    port=3305,
    user='root',
    password='123456',
    database='studio_management',
    charset='utf8mb4'
)

try:
    with connection.cursor() as cursor:
        cursor.execute('SHOW TABLES')
        tables = cursor.fetchall()
        print('=' * 50)
        print('Database: studio_management')
        print('=' * 50)
        print(f'{"序号":<6} {"表名":<40}')
        print('-' * 50)
        for i, (table,) in enumerate(tables, 1):
            print(f'{i:<6} {table:<40}')
        print('=' * 50)
        print(f'Total: {len(tables)} tables')
finally:
    connection.close()
