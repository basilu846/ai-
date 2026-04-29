# -*- coding: utf-8 -*-
import pymysql
from datetime import datetime, timedelta
import random

conn = pymysql.connect(host='localhost', port=3305, user='root', password='123456', database='studio_management', charset='utf8mb4')
c = conn.cursor()

now = datetime.now()
today = now.date()

print("=== 开始填充测试数据 ===\n")

# ========== 1. 补充用户数据 ==========
new_students = [
    ('2022010101', '王建国', 'student', '人工智能', '13800138001', 'wangjg@ai.edu'),
    ('2022010102', '赵婉儿', 'student', '人工智能', '13800138002', 'zhaowe@ai.edu'),
    ('2022010103', '周杰', 'student', '人工智能', '13800138003', 'zhouj@ai.edu'),
    ('2022010104', '吴静', 'student', '人工智能', '13800138004', 'wuj@ai.edu'),
    ('2022010201', '郑浩', 'student', '软件工程', '13900139001', 'zhengh@se.edu'),
    ('2022010202', '陈晓丽', 'student', '软件工程', '13900139002', 'chenxl@se.edu'),
    ('2022010203', '林志强', 'student', '软件工程', '13900139003', 'linzq@se.edu'),
    ('2022010301', '黄磊', 'student', '嵌入式', '13700137001', 'huangl@embed.edu'),
    ('2022010302', '孙雪梅', 'student', '嵌入式', '13700137002', 'sunxm@embed.edu'),
    ('2022010303', '杨帆', 'student', '嵌入式', '13700137003', 'yangf@embed.edu'),
    ('2023010401', '刘洋', 'student', '数据科学', '13600136001', 'liuyang@ds.edu'),
    ('2023010402', '李娜', 'student', '数据科学', '13600136002', 'lina@ds.edu'),
    ('2023010403', '张伟', 'student', '数据科学', '13600136003', 'zhangw@ds.edu'),
]

# password=123456 的哈希
pwd_hash = 'e10adc3949ba59abbe56e057f20f883e'

user_ids = {}
for sid, name, role, major, phone, email in new_students:
    c.execute('''INSERT INTO users (student_id, password, name, role, major, phone, email, is_password_changed, is_active, created_at, updated_at)
                 VALUES (%s, %s, %s, %s, %s, %s, %s, 1, 1, %s, %s)''',
              (sid, pwd_hash, name, role, major, phone, email, now, now))
    c.execute('SELECT LAST_INSERT_ID()')
    user_ids[name] = c.fetchone()[0]

# 原有学生ID
user_ids['李同学'] = 3
user_ids['张三'] = 8
user_ids['李四'] = 9
user_ids['张老师'] = 2
user_ids['李老师'] = 7
print(f'[1] 用户: 新增 {len(new_students)} 名学生用户')

# ========== 2. 工作室成员 ==========
ai_members = [
    (1, 3, '2023010101', '李同学', 'approved', now - timedelta(days=120)),
    (1, user_ids['王建国'], '2022010101', '王建国', 'approved', now - timedelta(days=100)),
    (1, user_ids['赵婉儿'], '2022010102', '赵婉儿', 'approved', now - timedelta(days=95)),
    (1, user_ids['周杰'], '2022010103', '周杰', 'approved', now - timedelta(days=90)),
    (1, user_ids['吴静'], '2022010104', '吴静', 'approved', now - timedelta(days=85)),
    (1, user_ids['李娜'], '2023010402', '李娜', 'approved', now - timedelta(days=60)),
    (1, user_ids['张伟'], '2023010403', '张伟', 'approved', now - timedelta(days=30)),
]
embed_members = [
    (2, 8, '24302140217', '张三', 'approved', now - timedelta(days=110)),
    (2, 9, '1234567890', '李四', 'approved', now - timedelta(days=105)),
    (2, user_ids['郑浩'], '2022010201', '郑浩', 'approved', now - timedelta(days=80)),
    (2, user_ids['陈晓丽'], '2022010202', '陈晓丽', 'approved', now - timedelta(days=75)),
    (2, user_ids['黄磊'], '2022010301', '黄磊', 'approved', now - timedelta(days=70)),
    (2, user_ids['孙雪梅'], '2022010302', '孙雪梅', 'approved', now - timedelta(days=65)),
    (2, user_ids['杨帆'], '2022010303', '杨帆', 'approved', now - timedelta(days=50)),
    (2, user_ids['刘洋'], '2023010401', '刘洋', 'approved', now - timedelta(days=20)),
]

for studio_id, uid, sid, name, status, created in ai_members + embed_members:
    try:
        c.execute('''INSERT INTO studio_members (studio_id, user_id, student_id, name, apply_reason, status, reviewed_by, reviewed_at, created_at, updated_at)
                     VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)''',
                  (studio_id, uid, sid, name, '热爱技术，希望参与项目实践', status, 2 if studio_id==1 else 7,
                   now if status=='approved' else None, created, now))
    except Exception as e:
        pass

print(f'[2] 工作室成员: AI工作室 {len(ai_members)}人, 嵌入式工作室 {len(embed_members)}人')

# ========== 3. 项目数据 ==========
projects_data = [
    # AI创新工作室项目 (studio_id, name, type, leader_id, status, progress, description, start_date, end_date, created_by)
    (1, '智能图像识别系统', 'self_research', 3, 'ongoing', 60,
     '基于深度学习的图像识别系统，支持多目标检测与分类',
     today - timedelta(days=60), today + timedelta(days=30), 2),
    (1, '自然语言处理引擎', 'enterprise', 3, 'ongoing', 35,
     '企业合同智能审阅系统开发',
     today - timedelta(days=30), today + timedelta(days=60), 2),
    (1, 'AI作品集展示平台', 'self_research', user_ids['王建国'], 'done', 100,
     '工作室成员AI作品统一展示平台',
     today - timedelta(days=90), today - timedelta(days=10), 2),
    # 嵌入式工作室项目
    (2, '智能小车控制系统', 'self_research', 8, 'ongoing', 75,
     '基于STM32的自主导航智能小车',
     today - timedelta(days=45), today + timedelta(days=15), 7),
    (2, '工业物联网网关', 'enterprise', 8, 'not_started', 0,
     '工厂设备数据采集与远程监控系统',
     today + timedelta(days=5), today + timedelta(days=90), 7),
]

project_ids = []
for studio_id, name, ptype, leader_id, status, progress, desc, start, end, creator in projects_data:
    c.execute('''INSERT INTO projects (studio_id, name, type, leader_id, status, progress, description, start_date, end_date, created_by, created_at, updated_at)
                 VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)''',
              (studio_id, name, ptype, leader_id, status, progress, desc, start, end, creator, now, now))
    c.execute('SELECT LAST_INSERT_ID()')
    pid = c.fetchone()[0]
    project_ids.append(pid)

print(f'[3] 项目: 新增 {len(projects_data)} 个项目')

# ========== 4. 项目成员 ==========
# 使用占位索引0-4，INSERT时映射到真实project_id
project_members_raw = [
    # 智能图像识别系统 (idx=0)
    (0, 3, 'leader'),
    (0, user_ids['王建国'], 'member'),
    (0, user_ids['赵婉儿'], 'member'),
    (0, user_ids['周杰'], 'member'),
    # 自然语言处理引擎 (idx=1)
    (1, 3, 'leader'),
    (1, user_ids['吴静'], 'member'),
    (1, user_ids['李娜'], 'member'),
    (1, user_ids['张伟'], 'member'),
    # AI作品集展示平台 (idx=2)
    (2, user_ids['王建国'], 'leader'),
    (2, user_ids['赵婉儿'], 'member'),
    (2, user_ids['周杰'], 'member'),
    (2, user_ids['吴静'], 'member'),
    # 智能小车控制系统 (idx=3)
    (3, 8, 'leader'),
    (3, user_ids['郑浩'], 'member'),
    (3, user_ids['黄磊'], 'member'),
    (3, user_ids['孙雪梅'], 'member'),
    # 工业物联网网关 (idx=4)
    (4, 8, 'leader'),
    (4, user_ids['陈晓丽'], 'member'),
    (4, user_ids['杨帆'], 'member'),
]

for idx, uid, role in project_members_raw:
    try:
        c.execute('INSERT INTO project_members (project_id, user_id, role, joined_at) VALUES (%s,%s,%s,%s)',
                  (project_ids[idx], uid, role, now))
    except: pass

print(f'[4] 项目成员: 新增 {len(project_members_raw)} 条记录')

# ========== 5. 任务数据 ==========
# 使用占位项目索引0-4，INSERT时映射
tasks_raw = [
    # 项目1 idx=0 - 智能图像识别系统
    (0, '数据集采集与标注', '收集10000张标注图像', 3, 'high', 'done', today - timedelta(days=55), now - timedelta(days=20), 3),
    (0, '模型选型与训练', '对比ResNet/VGG/EfficientNet性能', user_ids['王建国'], 'high', 'in_progress', today - timedelta(days=40), today + timedelta(days=5), 3),
    (0, '模型优化与部署', '模型压缩与TensorRT部署', user_ids['赵婉儿'], 'medium', 'pending', today - timedelta(days=20), today + timedelta(days=20), 3),
    (0, '前端界面开发', '图像上传与结果显示界面', user_ids['周杰'], 'low', 'in_progress', today - timedelta(days=15), today + timedelta(days=15), 3),
    (0, '系统测试与文档', '功能测试与用户手册编写', 3, 'medium', 'pending', today, today + timedelta(days=30), 3),
    # 项目2 idx=1 - 自然语言处理引擎
    (1, '需求分析与方案设计', '企业合同审阅需求调研', 3, 'high', 'done', today - timedelta(days=28), now - timedelta(days=15), 3),
    (1, 'NER实体识别模型', '合同关键实体(金额/日期/双方)识别', user_ids['吴静'], 'high', 'in_progress', today - timedelta(days=14), today + timedelta(days=15), 3),
    (1, '文本相似度比对', '合同条款与标准模板比对', user_ids['李娜'], 'medium', 'pending', today - timedelta(days=7), today + timedelta(days=25), 3),
    (1, '后端API开发', 'FastAPI接口封装', user_ids['张伟'], 'medium', 'in_progress', today - timedelta(days=7), today + timedelta(days=30), 3),
    # 项目3 idx=2 - AI作品集展示平台
    (2, '平台架构设计', '前后端分离架构设计', user_ids['王建国'], 'high', 'done', today - timedelta(days=88), now - timedelta(days=60), 3),
    (2, '前端开发', 'Vue3作品展示页面', user_ids['赵婉儿'], 'high', 'done', today - timedelta(days=60), now - timedelta(days=30), 3),
    (2, '后端开发', '作品上传与管理API', user_ids['周杰'], 'high', 'done', today - timedelta(days=60), now - timedelta(days=25), 3),
    (2, '数据库设计', '作品数据模型与存储', user_ids['吴静'], 'medium', 'done', today - timedelta(days=70), now - timedelta(days=40), 3),
    # 项目4 idx=3 - 智能小车控制系统
    (3, '硬件原理图设计', 'STM32最小系统与电机驱动', 8, 'high', 'done', today - timedelta(days=42), now - timedelta(days=25), 7),
    (3, '嵌入式程序开发', '电机控制与传感器数据采集', user_ids['郑浩'], 'high', 'in_progress', today - timedelta(days=25), today + timedelta(days=3), 7),
    (3, 'SLAM算法实现', '激光雷达建图与定位', user_ids['黄磊'], 'high', 'in_progress', today - timedelta(days=14), today + timedelta(days=10), 7),
    (3, 'APP开发', '小车遥控与状态监控', user_ids['孙雪梅'], 'medium', 'pending', today, today + timedelta(days=15), 7),
    # 项目5 idx=4 - 工业物联网网关
    (4, '网关硬件选型', '工业级边缘计算设备选型', 8, 'high', 'done', today + timedelta(days=2), now + timedelta(days=5), 7),
    (4, '通信协议开发', 'Modbus/OPCUA协议适配', user_ids['陈晓丽'], 'high', 'pending', today + timedelta(days=6), today + timedelta(days=35), 7),
    (4, '云平台对接', '阿里云IoT平台数据上传', user_ids['杨帆'], 'medium', 'pending', today + timedelta(days=20), today + timedelta(days=60), 7),
]

task_ids = []
for idx, title, desc, assignee_id, priority, status, due, completed, created_by in tasks_raw:
    c.execute('''INSERT INTO tasks (project_id, title, description, assignee_id, priority, status, due_date, completed_at, created_by, created_at, updated_at)
                 VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)''',
              (project_ids[idx], title, desc, assignee_id, priority, status, due,
               completed if status=='done' else None, created_by, now, now))
    c.execute('SELECT LAST_INSERT_ID()')
    task_ids.append(c.fetchone()[0])

print(f'[5] 任务: 新增 {len(tasks_raw)} 个任务')

# ========== 6. 成果数据 ==========
achievements_data = [
    (1, '智能图像识别系统获校级优秀项目', '基于深度学习的图像识别系统，在校内AI竞赛中获得一等奖，项目已部署于学院实验室', 'project', 0,
     '张三,李同学,王建国', '2024-12-01', 15, 'published', 2),
    (1, '全国大学生人工智能竞赛二等奖', '自然语言处理引擎项目代表学校参加全国赛，获得二等奖', 'competition', None,
     '李同学,吴静,李娜', '2024-11-15', 8, 'published', 2),
    (2, '嵌入式系统设计大赛省赛一等奖', '智能小车控制系统在省赛中脱颖而出', 'competition', 3,
     '张三,郑浩,黄磊', '2024-10-20', 12, 'published', 7),
    (1, '一种图像识别算法发明专利', '已提交图像识别相关发明专利申请', 'patent', None,
     '李同学', '2024-09-01', 3, 'published', 2),
    (1, 'AI作品集展示平台上线', '工作室成员作品统一展示平台正式上线运行', 'project', 2,
     '王建国,赵婉儿,周杰', '2025-01-10', 6, 'published', 2),
]

for studio_id, title, desc, category, pidx, authors, pub_time, views, status, creator in achievements_data:
    real_pid = project_ids[pidx] if pidx is not None else None
    c.execute('''INSERT INTO achievements (studio_id, title, description, category, project_id, author_ids, author_names, publish_time, view_count, status, created_by, created_at, updated_at)
                 VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)''',
              (studio_id, title, desc, category, real_pid, '', authors, pub_time, views, status, creator, now, now))

print(f'[6] 成果: 新增 {len(achievements_data)} 条记录')

# ========== 7. 竞赛数据 ==========
competitions_data = [
    (1, '2026全国大学生AI创意赛', 'national', '中国人工智能学会', today + timedelta(days=30), today + timedelta(days=60),
     '全国高校AI创意作品竞赛，要求原创性强、技术先进', '全日制在校生，3-5人团队', '一等奖5000元', 'registration', 2),
    (1, '校内AI算法挑战赛', 'school', 'AI学院', today - timedelta(days=5), today + timedelta(days=10),
     '院内AI算法能力竞赛，考察算法设计与实现能力', 'AI学院所有学生', '一等奖500元', 'ongoing', 2),
    (2, '全国大学生嵌入式大赛', 'provincial', '教育部高等学校计算机类专业教学指导委员会', today + timedelta(days=45), today + timedelta(days=90),
     '嵌入式系统设计与应用竞赛', '全日制在校生，2-4人团队', '省赛一等奖晋级国赛', 'registration', 7),
]

for studio_id, name, level, organizer, reg_deadline, contest_time, desc, req, award, status, creator in competitions_data:
    c.execute('''INSERT INTO competitions (studio_id, name, level, organizer, registration_deadline, contest_time, description, requirements, award_level, status, created_by, created_at, updated_at)
                 VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)''',
              (studio_id, name, level, organizer, reg_deadline, contest_time, desc, req, award, status, creator, now, now))

print(f'[7] 竞赛: 新增 {len(competitions_data)} 条记录')

# ========== 8. 设备数据 ==========
equipment_data = [
    (1, '深度学习服务器', 'computer', 'NVIDIA DGX A100', 'SN20240001', '2024-01-15', '80000', 'available', 'AI创新工作室A区', '8卡A100服务器，用于大规模模型训练', 2),
    (1, '高性能GPU工作站', 'computer', 'Dell Precision 7760', 'SN20240002', '2024-02-01', '35000', 'in_use', 'AI创新工作室B区', 'RTX 4090工作站', 2),
    (1, '激光雷达', 'measuring', 'Velodyne VLP-16', 'SN20230005', '2023-06-10', '12000', 'available', 'AI创新工作室C区', '16线3D激光雷达，用于SLAM研究', 2),
    (2, '示波器', 'measuring', 'Keysight DSOX3024T', 'SN20220001', '2022-09-01', '15000', 'available', '嵌入式工作室1', '200MHz四通道示波器', 7),
    (2, 'STM32开发板套装', 'experimental', 'STM32F4 Discovery Kit', 'SN20230010', '2023-03-15', '500', 'in_use', '嵌入式工作室2', 'STM32F4系列开发板，每套10片', 7),
    (2, '3D打印机', 'experimental', 'Creality Ender-3 S1', 'SN20230015', '2023-08-20', '3000', 'maintenance', '嵌入式工作室3', '快速原型制作设备', 7),
]

for studio_id, name, category, model, serial, purchase, price, status, location, desc, creator in equipment_data:
    c.execute('''INSERT INTO equipment (studio_id, name, category, model, serial_number, purchase_date, price, status, location, description, created_by, created_at, updated_at)
                 VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)''',
              (studio_id, name, category, model, serial, purchase, price, status, location, desc, creator, now, now))

print(f'[8] 设备: 新增 {len(equipment_data)} 条记录')

# ========== 9. 考勤数据 ==========
# 已有2条，继续添加最近一个月的考勤记录
attendance_records = []
for uid, studio_id in [(3,1),(user_ids['王建国'],1),(user_ids['赵婉儿'],1),(user_ids['周杰'],1),
                        (8,2),(user_ids['郑浩'],2),(user_ids['黄磊'],2)]:
    for day_offset in range(1, 32):
        date = today - timedelta(days=day_offset)
        if date.weekday() >= 5:  # 周末跳过
            continue
        check_in = datetime.combine(date, datetime.strptime('09:00', '%H:%M').time()) + timedelta(minutes=random.randint(-15, 30))
        check_out = datetime.combine(date, datetime.strptime('18:00', '%H:%M').time()) + timedelta(hours=random.randint(0,2), minutes=random.randint(0,30))
        status = random.choices(['present', 'present', 'present', 'late', 'early'], weights=[70, 15, 10, 3, 2])[0]
        if status == 'late':
            check_in += timedelta(minutes=random.randint(5, 30))
        if status == 'early':
            check_out -= timedelta(hours=random.randint(1, 2))
        attendance_records.append((uid, studio_id, date, check_in, check_out, status))

for uid, studio_id, date, check_in, check_out, status in attendance_records:
    try:
        c.execute('''INSERT INTO attendances (user_id, studio_id, date, check_in_time, check_out_time, status, duration_hours, created_at, updated_at)
                     VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)''',
                  (uid, studio_id, date, check_in, check_out, status, int((check_out-check_in).seconds/3600), now, now))
    except: pass

print(f'[9] 考勤: 新增 {len(attendance_records)} 条记录')

# ========== 10. 公告数据 ==========
announcements_data = [
    (1, 'AI创新工作室2026年春季招新公告', 'AI创新工作室春季招新正式启动！欢迎对人工智能感兴趣的同学加入。我们提供：\n1. 丰富的项目实践机会\n2. 专业的技术培训指导\n3. 良好的学术氛围\n\n招新对象：全校本科生、研究生\n报名截止：2026-04-30', 'recruitment',
     'https://picsum.photos/800/400?random=1', 'published', 1, 2),
    (1, '关于举办首届AI创意大赛的通知', '为激发学生创新思维，现举办AI创意大赛。参赛要求：\n- 作品具有创新性和实用性\n- 使用人工智能相关技术\n- 团队参赛，人数2-5人\n\n一等奖奖金3000元！', 'competition',
     'https://picsum.photos/800/400?random=2', 'published', 1, 2),
    (2, '嵌入式工作室设备使用须知', '为规范工作室设备管理，现制定以下规定：\n1. 使用设备需提前预约\n2. 贵重设备需登记使用记录\n3. 借用设备需按时归还\n\n违者将限制使用权限。', 'notice',
     None, 'published', 1, 7),
    (1, '工作室寒假开放时间安排', '寒假期间工作室正常开放，开放时间为每日9:00-21:00。请留校同学遵守管理规定，注意用电安全。祝大家假期愉快！', 'general',
     None, 'published', 1, 2),
    (1, '项目中期检查通知', '各项目组注意：将于下周进行项目中期检查，请各组准备好项目进度汇报材料，包括任务完成情况、遇到的问题及下一步计划。', 'notice',
     None, 'published', 1, 2),
]

for studio_id, title, content, category, cover, status, is_top, publisher in announcements_data:
    c.execute('''INSERT INTO announcements (title, content, category, cover_image, is_top, is_banner, view_count, publisher_id, published_at, created_at, updated_at)
                 VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)''',
              (title, content, category, cover, is_top, 0, random.randint(20,200), publisher, now - timedelta(days=random.randint(1,30)), now, now))

print(f'[10] 公告: 新增 {len(announcements_data)} 条记录')

# ========== 11. 招新数据 ==========
recruitments_data = [
    (1, 'AI创新工作室2026春季招新', 'AI创新工作室新学期招新，面向全校招募对AI感兴趣的同学。无论你是零基础小白还是技术大佬，我们都欢迎你的加入！',
     '1. 对人工智能有浓厚兴趣\n2. 有责任心，能坚持\n3. 善于团队协作', 15,
     today - timedelta(days=10), today + timedelta(days=20), None, 'open', 2),
    (2, '嵌入式工作室招新公告', '嵌入式工作室长期招新！如果你对嵌入式开发、物联网、智能硬件感兴趣，欢迎加入我们。',
     '1. 电子/计算机相关专业优先\n2. 有51/STM32开发经验优先\n3. 时间充裕，能投入项目', 10,
     today - timedelta(days=20), today + timedelta(days=40), None, 'open', 7),
]

for studio_id, title, desc, req, count, start, end, interview, status, creator in recruitments_data:
    c.execute('''INSERT INTO recruitments (studio_id, title, description, requirements, recruitment_count, start_time, end_time, interview_time, status, created_by, created_at, updated_at)
                 VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)''',
              (studio_id, title, desc, req, count, start, end, interview, status, creator, now, now))

print(f'[11] 招新: 新增 {len(recruitments_data)} 条记录')

# ========== 12. 反馈数据 ==========
feedbacks_data = [
    (3, '李同学', 'student', 'suggestion', '建议增加项目经验的分享会', '希望能定期举办项目经验分享会，让不同项目组之间交流学习', 'pending', None, None, None, None),
    (user_ids['王建国'], '王建国', 'student', 'feedback', '服务器性能不足', '深度学习服务器在多人同时训练时明显变慢，建议升级或增加GPU资源', 'resolved', '已向学院申请预算，预计下学期增加一台GPU服务器', 2, now - timedelta(days=5), None),
    (8, '张三', 'student', 'suggestion', '增加嵌入式方向的学习资源', '建议工作室能提供更多嵌入式开发的学习视频和文档', 'processing', '已整理部分学习资料，上传至工作室云盘', 7, now - timedelta(days=2), None),
    (user_ids['赵婉儿'], '赵婉儿', 'student', 'complaint', '工作室网络不稳定', 'B区工作室WiFi信号很差，影响项目开发效率', 'resolved', '已联系网络中心更换路由器，问题已解决', 2, now - timedelta(days=10), None),
    (user_ids['郑浩'], '郑浩', 'student', 'feedback', '建议延长开放时间', '期末期间希望工作室能延迟关闭时间到晚上22:00', 'pending', None, None, None, None),
]

for uid, name, role, ftype, title, content, status, reply, replied_by, replied_at, contact in feedbacks_data:
    c.execute('''INSERT INTO feedbacks (user_id, user_name, user_role, type, title, content, status, reply, replied_by, replied_at, is_anonymous, contact, created_at, updated_at)
                 VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)''',
              (uid, name, role, ftype, title, content, status, reply, replied_by, replied_at, 0 if uid else 1, contact, now - timedelta(days=random.randint(1,30)), now))

print(f'[12] 反馈: 新增 {len(feedbacks_data)} 条记录')

# ========== 13. 项目资料数据 ==========
project_files_raw = [
    (0, '智能图像识别系统需求文档.pdf', 'pdf', '项目需求说明书', '/files/projects/1/requirements.pdf', 2048000, 3, 15),
    (0, '数据集标注规范_v2.xlsx', 'document', '图像标注规范，包含20类目标标注标准', '/files/projects/1/annotation_guide.xlsx', 512000, 3, 8),
    (0, '模型训练代码.zip', 'source_code', 'ResNet/EfficientNet训练代码', '/files/projects/1/train_code.zip', 10485760, user_ids['王建国'], 23),
    (1, 'NLP引擎技术方案.docx', 'document', '自然语言处理引擎总体技术方案', '/files/projects/1/nlp_solution.docx', 3584000, 3, 5),
    (2, '平台设计文档.md', 'document', 'AI作品集平台架构设计文档', '/files/projects/2/platform_design.md', 102400, user_ids['王建国'], 12),
    (3, '智能小车硬件原理图.pdf', 'pdf', 'STM32控制板原理图和PCB图', '/files/projects/3/hardware_schematic.pdf', 5120000, 8, 7),
    (3, 'SLAM算法代码.zip', 'source_code', '激光SLAM建图与定位算法实现', '/files/projects/3/slam_code.zip', 15728640, user_ids['黄磊'], 4),
]

for idx, name, ftype, desc, path, size, uid, downloads in project_files_raw:
    c.execute('''INSERT INTO project_files (project_id, name, file_type, description, file_path, file_size, upload_by, download_count, created_at, updated_at)
                 VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)''',
              (project_ids[idx], name, ftype, desc, path, size, uid, downloads, now, now))

print(f'[13] 项目资料: 新增 {len(project_files_raw)} 条记录')

conn.commit()
print('\n=== 所有测试数据填充完成！ ===')

# 验证
print('\n数据验证:')
for t in ['users','studios','projects','tasks','studio_members','project_members','achievements','competitions','equipment','attendances','announcements','recruitments','feedbacks','project_files','task_assignees']:
    c.execute('SELECT COUNT(*) FROM '+t)
    print(f'  {t}: {c.fetchone()[0]}')

conn.close()
