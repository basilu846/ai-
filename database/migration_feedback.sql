-- 反馈与密码重置请求表
-- 执行: source e:/code/ai\ zonghekaifa/jxgf/database/migration_feedback.sql

-- 用户反馈表
CREATE TABLE IF NOT EXISTS `feedbacks` (
  `id` BIGINT NOT NULL AUTO_INCREMENT COMMENT '反馈ID',
  `user_id` BIGINT COMMENT '反馈用户ID',
  `user_name` VARCHAR(50) NOT NULL COMMENT '反馈用户姓名',
  `user_role` ENUM('student', 'teacher') NOT NULL COMMENT '反馈用户角色',
  `type` ENUM('feedback', 'suggestion', 'complaint', 'other') DEFAULT 'feedback' COMMENT '反馈类型',
  `title` VARCHAR(200) NOT NULL COMMENT '反馈标题',
  `content` TEXT NOT NULL COMMENT '反馈内容',
  `status` ENUM('pending', 'processing', 'resolved', 'rejected') DEFAULT 'pending' COMMENT '状态',
  `reply` TEXT COMMENT '管理员回复',
  `replied_by` BIGINT COMMENT '回复人ID',
  `replied_at` DATETIME COMMENT '回复时间',
  `is_anonymous` BOOLEAN DEFAULT FALSE COMMENT '是否匿名',
  `contact` VARCHAR(100) COMMENT '联系方式',
  `created_at` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `updated_at` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  PRIMARY KEY (`id`),
  INDEX `idx_user_id` (`user_id`),
  INDEX `idx_status` (`status`),
  INDEX `idx_type` (`type`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='用户反馈表';

-- 密码重置请求表
CREATE TABLE IF NOT EXISTS `password_reset_requests` (
  `id` BIGINT NOT NULL AUTO_INCREMENT COMMENT '请求ID',
  `user_id` BIGINT COMMENT '用户ID',
  `student_id` VARCHAR(20) NOT NULL COMMENT '学号/工号',
  `name` VARCHAR(50) NOT NULL COMMENT '姓名',
  `reason` TEXT COMMENT '重置原因',
  `status` ENUM('pending', 'approved', 'rejected') DEFAULT 'pending' COMMENT '状态',
  `processed_by` BIGINT COMMENT '处理人ID',
  `processed_at` DATETIME COMMENT '处理时间',
  `admin_reply` TEXT COMMENT '处理回复',
  `created_at` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `updated_at` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  PRIMARY KEY (`id`),
  INDEX `idx_student_id` (`student_id`),
  INDEX `idx_status` (`status`),
  INDEX `idx_user_id` (`user_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='密码重置请求表';

SELECT 'Feedback and PasswordResetRequest tables created successfully!' AS result;
