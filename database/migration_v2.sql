-- ============================================
-- AI学院工作室管理系统 - 数据表迁移脚本 V2
-- 创建时间: 2026-04-13
-- 说明: 招新、成果、竞赛、考勤、设备、公告、消息、验证码、排班表
-- ============================================

SET NAMES utf8mb4;
SET FOREIGN_KEY_CHECKS = 0;

-- ----------------------------
-- 1. 招新管理表
-- ----------------------------
DROP TABLE IF EXISTS `recruitments`;
CREATE TABLE `recruitments` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `studio_id` bigint NOT NULL COMMENT '所属工作室ID',
  `title` varchar(200) NOT NULL COMMENT '招新标题',
  `description` text COMMENT '招新描述/要求',
  `requirements` text COMMENT '报名要求',
  `recruitment_count` int DEFAULT '0' COMMENT '计划招收人数',
  `start_time` datetime NOT NULL COMMENT '报名开始时间',
  `end_time` datetime NOT NULL COMMENT '报名结束时间',
  `interview_time` datetime DEFAULT NULL COMMENT '面试时间',
  `status` enum('draft','open','closed','interviewing','completed') DEFAULT 'draft' NOT NULL COMMENT '状态',
  `created_by` bigint NOT NULL COMMENT '创建人ID',
  `created_at` datetime DEFAULT CURRENT_TIMESTAMP NOT NULL,
  `updated_at` datetime DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP NOT NULL,
  PRIMARY KEY (`id`),
  KEY `idx_studio_id` (`studio_id`),
  KEY `idx_status` (`status`),
  CONSTRAINT `fk_recruitment_studio` FOREIGN KEY (`studio_id`) REFERENCES `studios` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='招新管理表';

-- ----------------------------
-- 2. 招新报名表
-- ----------------------------
DROP TABLE IF EXISTS `recruitment_applicants`;
CREATE TABLE `recruitment_applicants` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `recruitment_id` bigint NOT NULL COMMENT '招新ID',
  `user_id` bigint NOT NULL COMMENT '申请人ID',
  `name` varchar(50) NOT NULL COMMENT '申请人姓名',
  `student_id` varchar(20) NOT NULL COMMENT '学号',
  `major` varchar(100) DEFAULT NULL COMMENT '专业',
  `phone` varchar(20) DEFAULT NULL COMMENT '联系方式',
  `email` varchar(100) DEFAULT NULL COMMENT '邮箱',
  `self_introduction` text COMMENT '自我介绍',
  `experience` text COMMENT '相关经历',
  `status` enum('pending','interviewed','accepted','rejected') DEFAULT 'pending' NOT NULL COMMENT '状态',
  `interview_score` int DEFAULT NULL COMMENT '面试评分',
  `interview_feedback` text COMMENT '面试反馈',
  `interview_result` text COMMENT '面试结果备注',
  `created_at` datetime DEFAULT CURRENT_TIMESTAMP NOT NULL,
  `updated_at` datetime DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP NOT NULL,
  PRIMARY KEY (`id`),
  KEY `idx_recruitment_id` (`recruitment_id`),
  KEY `idx_user_id` (`user_id`),
  KEY `idx_status` (`status`),
  CONSTRAINT `fk_applicant_recruitment` FOREIGN KEY (`recruitment_id`) REFERENCES `recruitments` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='招新报名表';

-- ----------------------------
-- 3. 成果展示表
-- ----------------------------
DROP TABLE IF EXISTS `achievements`;
CREATE TABLE `achievements` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `studio_id` bigint NOT NULL COMMENT '所属工作室ID',
  `title` varchar(200) NOT NULL COMMENT '成果标题',
  `description` text COMMENT '成果描述',
  `category` enum('project','competition','paper','patent','other') DEFAULT 'project' NOT NULL COMMENT '成果类别',
  `cover_image` varchar(500) DEFAULT NULL COMMENT '封面图片URL',
  `images` text COMMENT '成果图片JSON',
  `attachments` text COMMENT '附件JSON',
  `project_id` bigint DEFAULT NULL COMMENT '关联项目ID',
  `author_ids` text COMMENT '作者ID列表JSON',
  `author_names` varchar(500) DEFAULT NULL COMMENT '作者姓名列表',
  `result` text COMMENT '成果结果/获奖信息',
  `publish_time` datetime DEFAULT NULL COMMENT '发布时间',
  `view_count` int DEFAULT '0' NOT NULL COMMENT '浏览次数',
  `status` enum('draft','published','archived') DEFAULT 'draft' NOT NULL COMMENT '状态',
  `created_by` bigint NOT NULL COMMENT '创建人ID',
  `created_at` datetime DEFAULT CURRENT_TIMESTAMP NOT NULL,
  `updated_at` datetime DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP NOT NULL,
  PRIMARY KEY (`id`),
  KEY `idx_studio_id` (`studio_id`),
  KEY `idx_category` (`category`),
  KEY `idx_status` (`status`),
  CONSTRAINT `fk_achievement_studio` FOREIGN KEY (`studio_id`) REFERENCES `studios` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='成果展示表';

-- ----------------------------
-- 4. 竞赛管理表
-- ----------------------------
DROP TABLE IF EXISTS `competitions`;
CREATE TABLE `competitions` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `studio_id` bigint NOT NULL COMMENT '所属工作室ID',
  `name` varchar(200) NOT NULL COMMENT '竞赛名称',
  `level` enum('school','city','provincial','national','international') DEFAULT 'school' NOT NULL COMMENT '竞赛级别',
  `organizer` varchar(200) DEFAULT NULL COMMENT '主办单位',
  `registration_deadline` datetime DEFAULT NULL COMMENT '报名截止时间',
  `contest_time` datetime DEFAULT NULL COMMENT '竞赛时间',
  `description` text COMMENT '竞赛描述',
  `requirements` text COMMENT '参赛要求',
  `award_level` text COMMENT '获奖等级说明',
  `status` enum('draft','registration','ongoing','completed','archived') DEFAULT 'draft' NOT NULL COMMENT '状态',
  `created_by` bigint NOT NULL COMMENT '创建人ID',
  `created_at` datetime DEFAULT CURRENT_TIMESTAMP NOT NULL,
  `updated_at` datetime DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP NOT NULL,
  PRIMARY KEY (`id`),
  KEY `idx_studio_id` (`studio_id`),
  KEY `idx_level` (`level`),
  KEY `idx_status` (`status`),
  CONSTRAINT `fk_competition_studio` FOREIGN KEY (`studio_id`) REFERENCES `studios` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='竞赛管理表';

-- ----------------------------
-- 5. 竞赛团队表
-- ----------------------------
DROP TABLE IF EXISTS `competition_teams`;
CREATE TABLE `competition_teams` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `competition_id` bigint NOT NULL COMMENT '竞赛ID',
  `name` varchar(100) NOT NULL COMMENT '团队名称',
  `leader_id` bigint NOT NULL COMMENT '团队负责人ID',
  `description` text COMMENT '团队介绍/分工',
  `status` enum('pending','approved','rejected','withdrawn') DEFAULT 'pending' NOT NULL COMMENT '状态',
  `award_result` varchar(100) DEFAULT NULL COMMENT '获奖结果',
  `final_score` int DEFAULT NULL COMMENT '最终得分',
  `rank` int DEFAULT NULL COMMENT '排名',
  `project_id` bigint DEFAULT NULL COMMENT '关联项目ID',
  `created_at` datetime DEFAULT CURRENT_TIMESTAMP NOT NULL,
  `updated_at` datetime DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP NOT NULL,
  PRIMARY KEY (`id`),
  KEY `idx_competition_id` (`competition_id`),
  KEY `idx_leader_id` (`leader_id`),
  CONSTRAINT `fk_team_competition` FOREIGN KEY (`competition_id`) REFERENCES `competitions` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='竞赛团队表';

-- ----------------------------
-- 6. 竞赛团队成员表
-- ----------------------------
DROP TABLE IF EXISTS `competition_team_members`;
CREATE TABLE `competition_team_members` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `team_id` bigint NOT NULL COMMENT '团队ID',
  `user_id` bigint NOT NULL COMMENT '成员ID',
  `role` varchar(50) DEFAULT NULL COMMENT '职责/分工',
  `joined_at` datetime DEFAULT CURRENT_TIMESTAMP NOT NULL,
  PRIMARY KEY (`id`),
  KEY `idx_team_id` (`team_id`),
  KEY `idx_user_id` (`user_id`),
  CONSTRAINT `fk_member_team` FOREIGN KEY (`team_id`) REFERENCES `competition_teams` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='竞赛团队成员表';

-- ----------------------------
-- 7. 竞赛进度报告表
-- ----------------------------
DROP TABLE IF EXISTS `competition_progress`;
CREATE TABLE `competition_progress` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `team_id` bigint NOT NULL COMMENT '团队ID',
  `title` varchar(200) NOT NULL COMMENT '进度标题',
  `content` text NOT NULL COMMENT '进度内容',
  `progress` int DEFAULT '0' NOT NULL COMMENT '完成进度百分比',
  `attachments` text COMMENT '附件JSON',
  `submit_by` bigint NOT NULL COMMENT '提交人ID',
  `created_at` datetime DEFAULT CURRENT_TIMESTAMP NOT NULL,
  `updated_at` datetime DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP NOT NULL,
  PRIMARY KEY (`id`),
  KEY `idx_team_id` (`team_id`),
  CONSTRAINT `fk_progress_team` FOREIGN KEY (`team_id`) REFERENCES `competition_teams` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='竞赛进度报告表';

-- ----------------------------
-- 8. 考勤记录表
-- ----------------------------
DROP TABLE IF EXISTS `attendances`;
CREATE TABLE `attendances` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `user_id` bigint NOT NULL COMMENT '用户ID',
  `studio_id` bigint NOT NULL COMMENT '工作室ID',
  `date` datetime NOT NULL COMMENT '考勤日期',
  `check_in_time` datetime DEFAULT NULL COMMENT '签到时间',
  `check_out_time` datetime DEFAULT NULL COMMENT '签退时间',
  `status` enum('absent','present','late','leave','early') DEFAULT 'present' NOT NULL COMMENT '状态',
  `duration_hours` int DEFAULT '0' COMMENT '出勤时长(小时)',
  `remark` varchar(500) DEFAULT NULL COMMENT '备注',
  `created_at` datetime DEFAULT CURRENT_TIMESTAMP NOT NULL,
  `updated_at` datetime DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP NOT NULL,
  PRIMARY KEY (`id`),
  KEY `idx_user_id` (`user_id`),
  KEY `idx_studio_id` (`studio_id`),
  KEY `idx_date` (`date`),
  CONSTRAINT `fk_attendance_studio` FOREIGN KEY (`studio_id`) REFERENCES `studios` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='考勤记录表';

-- ----------------------------
-- 9. 值班排班表
-- ----------------------------
DROP TABLE IF EXISTS `schedules`;
CREATE TABLE `schedules` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `studio_id` bigint NOT NULL COMMENT '工作室ID',
  `user_id` bigint NOT NULL COMMENT '值班人ID',
  `date` datetime NOT NULL COMMENT '值班日期',
  `start_time` datetime NOT NULL COMMENT '值班开始时间',
  `end_time` datetime NOT NULL COMMENT '值班结束时间',
  `is_active` tinyint(1) DEFAULT '1' NOT NULL COMMENT '是否有效',
  `created_by` bigint NOT NULL COMMENT '创建人ID',
  `created_at` datetime DEFAULT CURRENT_TIMESTAMP NOT NULL,
  `updated_at` datetime DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP NOT NULL,
  PRIMARY KEY (`id`),
  KEY `idx_studio_id` (`studio_id`),
  KEY `idx_user_id` (`user_id`),
  KEY `idx_date` (`date`),
  CONSTRAINT `fk_schedule_studio` FOREIGN KEY (`studio_id`) REFERENCES `studios` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='值班排班表';

-- ----------------------------
-- 10. 考勤统计表
-- ----------------------------
DROP TABLE IF EXISTS `attendance_statistics`;
CREATE TABLE `attendance_statistics` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `user_id` bigint NOT NULL COMMENT '用户ID',
  `studio_id` bigint NOT NULL COMMENT '工作室ID',
  `year` int NOT NULL COMMENT '统计年份',
  `month` int NOT NULL COMMENT '统计月份',
  `total_days` int DEFAULT '0' COMMENT '应出勤天数',
  `present_days` int DEFAULT '0' COMMENT '实际出勤天数',
  `absent_days` int DEFAULT '0' COMMENT '缺勤天数',
  `late_count` int DEFAULT '0' COMMENT '迟到次数',
  `leave_count` int DEFAULT '0' COMMENT '请假次数',
  `early_count` int DEFAULT '0' COMMENT '早退次数',
  `total_hours` int DEFAULT '0' COMMENT '总出勤时长',
  `updated_at` datetime DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP NOT NULL,
  PRIMARY KEY (`id`),
  KEY `idx_user_id` (`user_id`),
  KEY `idx_studio_id` (`studio_id`),
  KEY `idx_year_month` (`year`,`month`),
  CONSTRAINT `fk_stat_studio` FOREIGN KEY (`studio_id`) REFERENCES `studios` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='考勤统计表';

-- ----------------------------
-- 11. 设备表
-- ----------------------------
DROP TABLE IF EXISTS `equipment`;
CREATE TABLE `equipment` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `studio_id` bigint NOT NULL COMMENT '所属工作室ID',
  `name` varchar(100) NOT NULL COMMENT '设备名称',
  `category` enum('computer','printer','measuring','experimental','other') DEFAULT 'other' NOT NULL COMMENT '设备类别',
  `model` varchar(100) DEFAULT NULL COMMENT '设备型号',
  `serial_number` varchar(100) DEFAULT NULL COMMENT '设备序列号',
  `purchase_date` datetime DEFAULT NULL COMMENT '购买日期',
  `price` varchar(50) DEFAULT NULL COMMENT '设备价格',
  `status` enum('available','in_use','maintenance','scrapped') DEFAULT 'available' NOT NULL COMMENT '状态',
  `location` varchar(100) DEFAULT NULL COMMENT '存放位置',
  `description` text COMMENT '设备描述',
  `image_url` varchar(500) DEFAULT NULL COMMENT '设备图片',
  `created_by` bigint NOT NULL COMMENT '创建人ID',
  `created_at` datetime DEFAULT CURRENT_TIMESTAMP NOT NULL,
  `updated_at` datetime DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_serial_number` (`serial_number`),
  KEY `idx_studio_id` (`studio_id`),
  KEY `idx_category` (`category`),
  KEY `idx_status` (`status`),
  CONSTRAINT `fk_equipment_studio` FOREIGN KEY (`studio_id`) REFERENCES `studios` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='设备表';

-- ----------------------------
-- 12. 设备预约表
-- ----------------------------
DROP TABLE IF EXISTS `equipment_reservations`;
CREATE TABLE `equipment_reservations` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `equipment_id` bigint NOT NULL COMMENT '设备ID',
  `user_id` bigint NOT NULL COMMENT '预约人ID',
  `start_time` datetime NOT NULL COMMENT '预约开始时间',
  `end_time` datetime NOT NULL COMMENT '预约结束时间',
  `purpose` text COMMENT '使用目的',
  `status` enum('pending','approved','rejected','cancelled','completed') DEFAULT 'pending' NOT NULL COMMENT '状态',
  `approver_id` bigint DEFAULT NULL COMMENT '审批人ID',
  `approver_remark` text COMMENT '审批备注',
  `actual_return_time` datetime DEFAULT NULL COMMENT '实际归还时间',
  `created_at` datetime DEFAULT CURRENT_TIMESTAMP NOT NULL,
  `updated_at` datetime DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP NOT NULL,
  PRIMARY KEY (`id`),
  KEY `idx_equipment_id` (`equipment_id`),
  KEY `idx_user_id` (`user_id`),
  KEY `idx_status` (`status`),
  CONSTRAINT `fk_reservation_equipment` FOREIGN KEY (`equipment_id`) REFERENCES `equipment` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='设备预约表';

-- ----------------------------
-- 13. 全院公告表
-- ----------------------------
DROP TABLE IF EXISTS `announcements`;
CREATE TABLE `announcements` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `title` varchar(200) NOT NULL COMMENT '公告标题',
  `content` text NOT NULL COMMENT '公告内容',
  `category` enum('general','recruitment','competition','activity','notice') DEFAULT 'general' NOT NULL COMMENT '类别',
  `cover_image` varchar(500) DEFAULT NULL COMMENT '封面图片',
  `attachments` text COMMENT '附件JSON',
  `is_top` tinyint(1) DEFAULT '0' NOT NULL COMMENT '是否置顶',
  `is_banner` tinyint(1) DEFAULT '0' NOT NULL COMMENT '是否横幅展示',
  `view_count` int DEFAULT '0' NOT NULL COMMENT '浏览次数',
  `publisher_id` bigint NOT NULL COMMENT '发布人ID',
  `published_at` datetime DEFAULT NULL COMMENT '发布时间',
  `created_at` datetime DEFAULT CURRENT_TIMESTAMP NOT NULL,
  `updated_at` datetime DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP NOT NULL,
  PRIMARY KEY (`id`),
  KEY `idx_category` (`category`),
  KEY `idx_is_top` (`is_top`),
  KEY `idx_published_at` (`published_at`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='全院公告表';

-- ----------------------------
-- 14. 站内消息表
-- ----------------------------
DROP TABLE IF EXISTS `messages`;
CREATE TABLE `messages` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `sender_id` bigint NOT NULL COMMENT '发送人ID',
  `receiver_id` bigint NOT NULL COMMENT '接收人ID',
  `title` varchar(200) NOT NULL COMMENT '消息标题',
  `content` text NOT NULL COMMENT '消息内容',
  `type` enum('system','personal','notice','task','recruitment') DEFAULT 'personal' NOT NULL COMMENT '类型',
  `is_read` tinyint(1) DEFAULT '0' NOT NULL COMMENT '是否已读',
  `is_deleted` tinyint(1) DEFAULT '0' NOT NULL COMMENT '是否删除',
  `related_id` bigint DEFAULT NULL COMMENT '关联ID',
  `read_at` datetime DEFAULT NULL COMMENT '阅读时间',
  `created_at` datetime DEFAULT CURRENT_TIMESTAMP NOT NULL,
  PRIMARY KEY (`id`),
  KEY `idx_sender_id` (`sender_id`),
  KEY `idx_receiver_id` (`receiver_id`),
  KEY `idx_is_read` (`is_read`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='站内消息表';

-- ----------------------------
-- 15. 消息群组表
-- ----------------------------
DROP TABLE IF EXISTS `message_groups`;
CREATE TABLE `message_groups` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `title` varchar(200) NOT NULL COMMENT '群组名称/消息标题',
  `content` text NOT NULL COMMENT '消息内容',
  `type` enum('studio','all_teachers','all_students','custom') DEFAULT 'custom' NOT NULL COMMENT '发送范围',
  `sender_id` bigint NOT NULL COMMENT '发送人ID',
  `studio_id` bigint DEFAULT NULL COMMENT '工作室ID',
  `target_user_ids` text COMMENT '自定义目标用户ID列表JSON',
  `created_at` datetime DEFAULT CURRENT_TIMESTAMP NOT NULL,
  PRIMARY KEY (`id`),
  KEY `idx_type` (`type`),
  KEY `idx_sender_id` (`sender_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='消息群组表';

-- ----------------------------
-- 16. 验证码表
-- ----------------------------
DROP TABLE IF EXISTS `verification_codes`;
CREATE TABLE `verification_codes` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `user_id` bigint NOT NULL COMMENT '用户ID',
  `code` varchar(10) NOT NULL COMMENT '验证码',
  `action` enum('reset_password','delete_data','change_role','export_data','login_verify') NOT NULL COMMENT '操作类型',
  `email` varchar(100) DEFAULT NULL COMMENT '邮箱',
  `phone` varchar(20) DEFAULT NULL COMMENT '手机号',
  `is_used` tinyint(1) DEFAULT '0' NOT NULL COMMENT '是否已使用',
  `is_expired` tinyint(1) DEFAULT '0' NOT NULL COMMENT '是否已过期',
  `expires_at` datetime NOT NULL COMMENT '过期时间',
  `used_at` datetime DEFAULT NULL COMMENT '使用时间',
  `ip_address` varchar(50) DEFAULT NULL COMMENT '请求IP',
  `created_at` datetime DEFAULT CURRENT_TIMESTAMP NOT NULL,
  PRIMARY KEY (`id`),
  KEY `idx_user_id` (`user_id`),
  KEY `idx_code_action` (`code`,`action`),
  KEY `idx_expires_at` (`expires_at`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='验证码表';

SET FOREIGN_KEY_CHECKS = 1;

-- ============================================
-- 执行完成
-- ============================================
