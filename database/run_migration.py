"""执行数据库迁移脚本"""
import pymysql

# 读取SQL文件
with open(r'e:\code\ai zonghekaifa\jxgf\database\migration_v2.sql', 'r', encoding='utf-8') as f:
    sql_content = f.read()

# 移除BOM和注释
sql_content = sql_content.replace('\ufeff', '')
sql_content = sql_content.replace('-- ============================================\n-- AI学院工作室管理系统 - 数据表迁移脚本 V2\n-- 创建时间: 2026-04-13\n-- 说明: 招新、成果、竞赛、考勤、设备、公告、消息、验证码、排班表\n-- ============================================\n', '')
sql_content = sql_content.replace('-- ============================================\n-- 执行完成\n-- ============================================\n', '')

# 连接数据库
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
        # 设置字符集
        cursor.execute('SET NAMES utf8mb4')
        cursor.execute('SET FOREIGN_KEY_CHECKS = 0')

        # 分割并执行每条SQL
        statements = sql_content.split(';')
        for i, statement in enumerate(statements):
            statement = statement.strip()
            if statement and not statement.startswith('--'):
                try:
                    cursor.execute(statement)
                    print(f'[OK] 执行成功: {statement[:60]}...')
                except Exception as e:
                    print(f'[FAIL] 执行失败: {statement[:60]}...')
                    print(f'  Error: {e}')

        cursor.execute('SET FOREIGN_KEY_CHECKS = 1')
        connection.commit()
        print('\n[SUCCESS] Database migration completed!')

finally:
    connection.close()
