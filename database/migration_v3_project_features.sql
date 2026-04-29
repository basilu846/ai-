-- ============================================
-- AI学院工作室管理系统 - 数据表迁移脚本 V3
-- 创建时间: 2026-04-15
-- 说明: 项目资料管理、多学生任务分配
-- ============================================

SET NAMES utf8mb4;
SET FOREIGN_KEY_CHECKS = 0;

-- ----------------------------
-- 1. 项目资料/文件表
-- ----------------------------
DROP TABLE IF EXISTS `project_files`;
CREATE TABLE `project_files` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `project_id` bigint NOT NULL COMMENT '所属项目ID',
  `name` varchar(200) NOT NULL COMMENT '资料名称',
  `file_type` enum('document','source_code','pdf','video','compressed','other') DEFAULT 'document' NOT NULL COMMENT '文件类型',
  `description` text COMMENT '描述',
  `file_path` varchar(500) DEFAULT NULL COMMENT '文件存储路径',
  `file_size` int DEFAULT '0' COMMENT '文件大小(bytes)',
  `upload_by` bigint NOT NULL COMMENT '上传人ID',
  `download_count` int DEFAULT '0' NOT NULL COMMENT '下载次数',
  `created_at` datetime DEFAULT CURRENT_TIMESTAMP NOT NULL,
  `updated_at` datetime DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP NOT NULL,
  PRIMARY KEY (`id`),
  KEY `idx_project_id` (`project_id`),
  KEY `idx_file_type` (`file_type`),
  CONSTRAINT `fk_file_project` FOREIGN KEY (`project_id`) REFERENCES `projects` (`id`) ON DELETE CASCADE,
  CONSTRAINT `fk_file_uploader` FOREIGN KEY (`upload_by`) REFERENCES `users` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='项目资料表';

-- ----------------------------
-- 2. 任务分配者表（支持多学生分配）
-- ----------------------------
DROP TABLE IF EXISTS `task_assignees`;
CREATE TABLE `task_assignees` (
  `id` bigint NOT NULL AUTO_INCREMENT,
  `task_id` bigint NOT NULL COMMENT '任务ID',
  `user_id` bigint NOT NULL COMMENT '用户ID（学生）',
  `role` enum('assignee','collaborator','reviewer') DEFAULT 'assignee' NOT NULL COMMENT '角色',
  `progress` int DEFAULT '0' NOT NULL COMMENT '个人进度(0-100)',
  `status` enum('pending','in_progress','done') DEFAULT 'pending' NOT NULL COMMENT '状态',
  `assigned_at` datetime DEFAULT CURRENT_TIMESTAMP NOT NULL COMMENT '分配时间',
  `completed_at` datetime DEFAULT NULL COMMENT '完成时间',
  PRIMARY KEY (`id`),
  KEY `idx_task_id` (`task_id`),
  KEY `idx_user_id` (`user_id`),
  KEY `idx_status` (`status`),
  CONSTRAINT `fk_assignee_task` FOREIGN KEY (`task_id`) REFERENCES `tasks` (`id`) ON DELETE CASCADE,
  CONSTRAINT `fk_assignee_user` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE,
  UNIQUE KEY `uk_task_user` (`task_id`, `user_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='任务分配者表';

SET FOREIGN_KEY_CHECKS = 1;

-- ============================================
-- 执行完成
-- 说明：
-- - project_files: 存储项目的各类文档、源码、PDF、视频等资料，支持按类型分类和下载统计
-- - task_assignees: 支持将一个任务分配给多个学生，每个学生有独立的状态和进度跟踪
--   * assignee: 主要负责人
--   * collaborator: 协作者
--   * reviewer: 审核者
-- ============================================
