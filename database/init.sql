-- =============================================
-- AI学院工作室管理系统 - 数据库初始化脚本
-- MySQL 8.0
-- =============================================

-- 创建数据库
CREATE DATABASE IF NOT EXISTS `studio_management`
    DEFAULT CHARACTER SET utf8mb4
    DEFAULT COLLATE utf8mb4_unicode_ci;

USE `studio_management`;

-- =============================================
-- 1. 用户表 (统一存储管理员/教师/学生)
-- =============================================
DROP TABLE IF EXISTS `users`;
CREATE TABLE `users` (
    `id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '自增主键',
    `student_id` VARCHAR(20) NOT NULL COMMENT '学号/工号(登录账号,唯一)',
    `password` VARCHAR(255) NOT NULL COMMENT '密码哈希(bcrypt)',
    `name` VARCHAR(50) NOT NULL COMMENT '真实姓名',
    `role` ENUM('admin', 'teacher', 'student') NOT NULL DEFAULT 'student' COMMENT '角色: admin/teacher/student',
    `major` VARCHAR(100) DEFAULT NULL COMMENT '所属专业',
    `phone` VARCHAR(20) DEFAULT NULL COMMENT '联系方式',
    `email` VARCHAR(100) DEFAULT NULL COMMENT '邮箱',
    `is_password_changed` TINYINT(1) NOT NULL DEFAULT 0 COMMENT '是否已改初始密码: 0-否, 1-是',
    `is_active` TINYINT(1) NOT NULL DEFAULT 1 COMMENT '账号是否启用: 0-禁用, 1-启用',
    `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '账号创建时间',
    `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    PRIMARY KEY (`id`),
    UNIQUE KEY `uk_student_id` (`student_id`),
    KEY `idx_role` (`role`),
    KEY `idx_major` (`major`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='用户表(管理员/教师/学生)';

-- =============================================
-- 2. 工作室表
-- =============================================
DROP TABLE IF EXISTS `studios`;
CREATE TABLE `studios` (
    `id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '自增主键',
    `name` VARCHAR(100) NOT NULL COMMENT '工作室名称',
    `major` VARCHAR(100) NOT NULL COMMENT '所属专业',
    `teacher_id` BIGINT UNSIGNED NOT NULL COMMENT '负责人ID(关联users.id)',
    `description` TEXT DEFAULT NULL COMMENT '工作室简介',
    `status` ENUM('active', 'inactive') NOT NULL DEFAULT 'active' COMMENT '状态: active-正常, inactive-已停用',
    `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    PRIMARY KEY (`id`),
    UNIQUE KEY `uk_name` (`name`),
    KEY `idx_teacher_id` (`teacher_id`),
    KEY `idx_major` (`major`),
    CONSTRAINT `fk_studios_teacher` FOREIGN KEY (`teacher_id`) REFERENCES `users` (`id`) ON DELETE RESTRICT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='工作室表';

-- =============================================
-- 3. 工作室成员关系表 (核心业务驱动表)
-- =============================================
DROP TABLE IF EXISTS `studio_members`;
CREATE TABLE `studio_members` (
    `id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '自增主键',
    `studio_id` BIGINT UNSIGNED NOT NULL COMMENT '工作室ID',
    `user_id` BIGINT UNSIGNED DEFAULT NULL COMMENT '学生ID(审核前为NULL)',
    `student_id` VARCHAR(20) NOT NULL COMMENT '申请学号(冗余字段,用于未建号时标识)',
    `name` VARCHAR(50) NOT NULL COMMENT '申请姓名(冗余字段)',
    `apply_reason` TEXT DEFAULT NULL COMMENT '申请理由',
    `status` ENUM('pending', 'approved', 'rejected') NOT NULL DEFAULT 'pending' COMMENT '状态: pending-待审核, approved-已通过, rejected-已拒绝',
    `reject_reason` VARCHAR(255) DEFAULT NULL COMMENT '拒绝原因',
    `reviewed_by` BIGINT UNSIGNED DEFAULT NULL COMMENT '审核人ID',
    `reviewed_at` DATETIME DEFAULT NULL COMMENT '审核时间',
    `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '申请时间',
    `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    PRIMARY KEY (`id`),
    UNIQUE KEY `uk_studio_student` (`studio_id`, `student_id`),
    KEY `idx_user_id` (`user_id`),
    KEY `idx_status` (`status`),
    KEY `idx_student_id` (`student_id`),
    CONSTRAINT `fk_studio_members_studio` FOREIGN KEY (`studio_id`) REFERENCES `studios` (`id`) ON DELETE CASCADE,
    CONSTRAINT `fk_studio_members_user` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE SET NULL,
    CONSTRAINT `fk_studio_members_reviewer` FOREIGN KEY (`reviewed_by`) REFERENCES `users` (`id`) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='工作室成员关系表';

-- =============================================
-- 4. 项目表
-- =============================================
DROP TABLE IF EXISTS `projects`;
CREATE TABLE `projects` (
    `id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '自增主键',
    `studio_id` BIGINT UNSIGNED NOT NULL COMMENT '归属工作室ID',
    `name` VARCHAR(200) NOT NULL COMMENT '项目名称',
    `type` ENUM('self_research', 'enterprise') NOT NULL DEFAULT 'self_research' COMMENT '项目类型: self_research-自研, enterprise-校企合作',
    `leader_id` BIGINT UNSIGNED NOT NULL COMMENT '学生负责人ID(关联users.id)',
    `description` TEXT DEFAULT NULL COMMENT '项目描述',
    `status` ENUM('not_started', 'ongoing', 'done', 'archived') NOT NULL DEFAULT 'not_started' COMMENT '状态: not_started-未开始, ongoing-进行中, done-已完成, archived-已归档',
    `progress` TINYINT UNSIGNED NOT NULL DEFAULT 0 COMMENT '进度百分比(0-100)',
    `start_date` DATE DEFAULT NULL COMMENT '计划开始时间',
    `end_date` DATE DEFAULT NULL COMMENT '计划结束时间',
    `actual_end_date` DATE DEFAULT NULL COMMENT '实际结束时间',
    `created_by` BIGINT UNSIGNED NOT NULL COMMENT '创建人ID(教师)',
    `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    PRIMARY KEY (`id`),
    KEY `idx_studio_id` (`studio_id`),
    KEY `idx_leader_id` (`leader_id`),
    KEY `idx_status` (`status`),
    KEY `idx_created_by` (`created_by`),
    CONSTRAINT `fk_projects_studio` FOREIGN KEY (`studio_id`) REFERENCES `studios` (`id`) ON DELETE CASCADE,
    CONSTRAINT `fk_projects_leader` FOREIGN KEY (`leader_id`) REFERENCES `users` (`id`) ON DELETE RESTRICT,
    CONSTRAINT `fk_projects_creator` FOREIGN KEY (`created_by`) REFERENCES `users` (`id`) ON DELETE RESTRICT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='项目表';

-- =============================================
-- 5. 项目成员关系表
-- =============================================
DROP TABLE IF EXISTS `project_members`;
CREATE TABLE `project_members` (
    `id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '自增主键',
    `project_id` BIGINT UNSIGNED NOT NULL COMMENT '项目ID',
    `user_id` BIGINT UNSIGNED NOT NULL COMMENT '学生ID(关联users.id)',
    `role` ENUM('leader', 'member') NOT NULL DEFAULT 'member' COMMENT '项目内角色: leader-负责人, member-成员',
    `joined_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '加入时间',
    PRIMARY KEY (`id`),
    UNIQUE KEY `uk_project_user` (`project_id`, `user_id`),
    KEY `idx_user_id` (`user_id`),
    CONSTRAINT `fk_project_members_project` FOREIGN KEY (`project_id`) REFERENCES `projects` (`id`) ON DELETE CASCADE,
    CONSTRAINT `fk_project_members_user` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='项目成员关系表';

-- =============================================
-- 6. 任务表
-- =============================================
DROP TABLE IF EXISTS `tasks`;
CREATE TABLE `tasks` (
    `id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '自增主键',
    `project_id` BIGINT UNSIGNED NOT NULL COMMENT '归属项目ID',
    `title` VARCHAR(200) NOT NULL COMMENT '任务标题',
    `description` TEXT DEFAULT NULL COMMENT '任务描述',
    `assignee_id` BIGINT UNSIGNED DEFAULT NULL COMMENT '指派给学生ID(关联users.id)',
    `priority` ENUM('high', 'medium', 'low') NOT NULL DEFAULT 'medium' COMMENT '优先级: high-高, medium-中, low-低',
    `status` ENUM('pending', 'in_progress', 'done') NOT NULL DEFAULT 'pending' COMMENT '状态: pending-待处理, in_progress-进行中, done-已完成',
    `due_date` DATE DEFAULT NULL COMMENT '截止日期',
    `completed_at` DATETIME DEFAULT NULL COMMENT '完成时间',
    `created_by` BIGINT UNSIGNED NOT NULL COMMENT '创建人ID',
    `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '状态最后更新时间',
    PRIMARY KEY (`id`),
    KEY `idx_project_id` (`project_id`),
    KEY `idx_assignee_id` (`assignee_id`),
    KEY `idx_status` (`status`),
    KEY `idx_priority` (`priority`),
    CONSTRAINT `fk_tasks_project` FOREIGN KEY (`project_id`) REFERENCES `projects` (`id`) ON DELETE CASCADE,
    CONSTRAINT `fk_tasks_assignee` FOREIGN KEY (`assignee_id`) REFERENCES `users` (`id`) ON DELETE SET NULL,
    CONSTRAINT `fk_tasks_creator` FOREIGN KEY (`created_by`) REFERENCES `users` (`id`) ON DELETE RESTRICT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='任务表';

-- =============================================
-- 7. 系统操作日志表
-- =============================================
DROP TABLE IF EXISTS `operation_logs`;
CREATE TABLE `operation_logs` (
    `id` BIGINT UNSIGNED NOT NULL AUTO_INCREMENT COMMENT '自增主键',
    `user_id` BIGINT UNSIGNED DEFAULT NULL COMMENT '操作用户ID',
    `action` VARCHAR(50) NOT NULL COMMENT '操作类型',
    `resource_type` VARCHAR(50) NOT NULL COMMENT '资源类型',
    `resource_id` BIGINT UNSIGNED DEFAULT NULL COMMENT '资源ID',
    `detail` JSON DEFAULT NULL COMMENT '操作详情',
    `ip_address` VARCHAR(50) DEFAULT NULL COMMENT 'IP地址',
    `user_agent` VARCHAR(500) DEFAULT NULL COMMENT '用户代理',
    `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '操作时间',
    PRIMARY KEY (`id`),
    KEY `idx_user_id` (`user_id`),
    KEY `idx_action` (`action`),
    KEY `idx_resource` (`resource_type`, `resource_id`),
    KEY `idx_created_at` (`created_at`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='系统操作日志表';

-- =============================================
-- 初始化种子数据
-- =============================================

-- 插入管理员账号 (密码: admin123)
-- 密码哈希使用的是 bcrypt，$2b$12$为bcrypt默认cost factor
INSERT INTO `users` (`student_id`, `password`, `name`, `role`, `major`, `is_password_changed`) VALUES
('admin001', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/X4bMxNJLgFGMEV/Gq', '系统管理员', 'admin', '计算机学院', 1);

-- 插入教师账号 (密码: teacher123)
INSERT INTO `users` (`student_id`, `password`, `name`, `role`, `major`, `is_password_changed`) VALUES
('T2020001', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/X4bMxNJLgFGMEV/Gq', '李明华', 'teacher', '人工智能', 1),
('T2020002', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/X4bMxNJLgFGMEV/Gq', '王建国', 'teacher', '软件工程', 1);

-- 插入学生账号 (密码: 123456，即学号后6位)
INSERT INTO `users` (`student_id`, `password`, `name`, `role`, `major`, `is_password_changed`) VALUES
('2023010101', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/X4bMxNJLgFGMEV/Gq', '张三', 'student', '人工智能', 1),
('2023010102', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/X4bMxNJLgFGMEV/Gq', '李四', 'student', '人工智能', 1),
('2023010103', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/X4bMxNJLgFGMEV/Gq', '王五', 'student', '软件工程', 1);

-- 插入工作室数据
INSERT INTO `studios` (`name`, `major`, `teacher_id`, `description`) VALUES
('AI视觉校企合作工作室', '人工智能', 2, '专注于计算机视觉、图像识别、目标检测等领域，与企业合作开展项目研发。'),
('嵌入式系统工作室', '电子信息工程', 2, '从事嵌入式系统开发、物联网设备研制、智能硬件研发等工作。'),
('机器学习工作室', '人工智能', 3, '研究机器学习算法、数据挖掘、推荐系统等技术方向。'),
('软件开发工作室', '软件工程', 3, '企业级应用开发、Web前端开发、移动端开发等技术方向。');

-- 插入工作室成员关系 (工作室-学生)
INSERT INTO `studio_members` (`studio_id`, `user_id`, `student_id`, `name`, `status`) VALUES
(1, 4, '2023010101', '张三', 'approved'),
(1, 5, '2023010102', '李四', 'approved'),
(2, 6, '2023010103', '王五', 'approved'),
(3, 4, '2023010101', '张三', 'approved');

-- 插入项目数据
INSERT INTO `projects` (`studio_id`, `name`, `type`, `leader_id`, `description`, `status`, `progress`, `start_date`, `end_date`, `created_by`) VALUES
(1, '智慧校园车牌识别系统', 'enterprise', 4, '基于YOLOv8实现校园内车辆识别与管理', 'ongoing', 60, '2024-03-01', '2024-06-30', 2),
(1, '人脸识别考勤系统', 'enterprise', 5, '利用深度学习实现无感考勤', 'ongoing', 30, '2024-04-01', '2024-08-31', 2),
(3, '推荐算法优化研究', 'self_research', 4, '优化协同过滤算法，提升推荐准确率', 'not_started', 0, '2024-05-01', '2024-12-31', 3);

-- 插入项目成员关系
INSERT INTO `project_members` (`project_id`, `user_id`, `role`) VALUES
(1, 4, 'leader'),
(1, 5, 'member'),
(2, 5, 'leader'),
(3, 4, 'leader');

-- 插入任务数据
INSERT INTO `tasks` (`project_id`, `title`, `description`, `assignee_id`, `priority`, `status`, `due_date`, `created_by`) VALUES
(1, '数据采集与标注', '采集校园内1000张车牌图片并完成标注', 5, 'high', 'done', '2024-03-15', 2),
(1, '模型训练与优化', '使用YOLOv8进行模型训练', 4, 'high', 'in_progress', '2024-04-30', 2),
(1, '系统集成测试', '将识别模块集成到现有管理系统', 5, 'medium', 'pending', '2024-05-31', 2),
(2, '数据集构建', '收集人脸图像数据', 5, 'high', 'in_progress', '2024-04-30', 2),
(2, '模型选型', '比较不同人脸识别模型的优劣', 5, 'medium', 'pending', '2024-05-15', 2);

-- =============================================
-- 创建视图：方便查询
-- =============================================

-- 工作室详情视图
CREATE OR REPLACE VIEW `v_studio_details` AS
SELECT
    s.id,
    s.name,
    s.major,
    s.description,
    s.status,
    s.created_at,
    u.name AS teacher_name,
    u.id AS teacher_id,
    COUNT(DISTINCT sm.id) AS member_count,
    COUNT(DISTINCT CASE WHEN sm.status = 'approved' THEN sm.id END) AS approved_member_count,
    COUNT(DISTINCT p.id) AS project_count
FROM studios s
LEFT JOIN users u ON s.teacher_id = u.id
LEFT JOIN studio_members sm ON s.id = sm.studio_id
LEFT JOIN projects p ON s.id = p.studio_id
GROUP BY s.id, s.name, s.major, s.description, s.status, s.created_at, u.name, u.id;

-- 项目详情视图
CREATE OR REPLACE VIEW `v_project_details` AS
SELECT
    p.id,
    p.name,
    p.type,
    p.description,
    p.status,
    p.progress,
    p.start_date,
    p.end_date,
    p.actual_end_date,
    s.name AS studio_name,
    s.id AS studio_id,
    u.name AS leader_name,
    u.id AS leader_id,
    creator.name AS created_by_name,
    COUNT(DISTINCT pm.id) AS member_count,
    COUNT(DISTINCT t.id) AS task_count,
    COUNT(DISTINCT CASE WHEN t.status = 'done' THEN t.id END) AS completed_task_count
FROM projects p
LEFT JOIN studios s ON p.studio_id = s.id
LEFT JOIN users u ON p.leader_id = u.id
LEFT JOIN users creator ON p.created_by = creator.id
LEFT JOIN project_members pm ON p.id = pm.project_id
LEFT JOIN tasks t ON p.id = t.project_id
GROUP BY p.id, p.name, p.type, p.description, p.status, p.progress, p.start_date, p.end_date, p.actual_end_date, s.name, s.id, u.name, u.id, creator.name;

-- 用户信息视图
CREATE OR REPLACE VIEW `v_user_info` AS
SELECT
    u.id,
    u.student_id,
    u.name,
    u.role,
    u.major,
    u.phone,
    u.email,
    u.is_password_changed,
    u.is_active,
    u.created_at,
    CASE
        WHEN u.role = 'teacher' THEN (SELECT COUNT(*) FROM studios WHERE teacher_id = u.id)
        WHEN u.role = 'student' THEN (SELECT COUNT(*) FROM studio_members WHERE user_id = u.id AND status = 'approved')
        ELSE 0
    END AS studio_count,
    CASE
        WHEN u.role = 'student' THEN (SELECT COUNT(*) FROM project_members WHERE user_id = u.id)
        ELSE 0
    END AS project_count
FROM users u;

-- =============================================
-- 创建存储过程：自动更新项目进度
-- =============================================
DELIMITER //

CREATE PROCEDURE `sp_update_project_progress`(IN p_project_id BIGINT)
BEGIN
    DECLARE total_tasks INT DEFAULT 0;
    DECLARE completed_tasks INT DEFAULT 0;

    SELECT COUNT(*) INTO total_tasks FROM tasks WHERE project_id = p_project_id;

    IF total_tasks > 0 THEN
        SELECT COUNT(*) INTO completed_tasks FROM tasks WHERE project_id = p_project_id AND status = 'done';
        UPDATE projects SET progress = FLOOR((completed_tasks / total_tasks) * 100) WHERE id = p_project_id;
    ELSE
        UPDATE projects SET progress = 0 WHERE id = p_project_id;
    END IF;
END //

DELIMITER ;

-- =============================================
-- 完成
-- =============================================
SELECT '数据库初始化完成!' AS message;
