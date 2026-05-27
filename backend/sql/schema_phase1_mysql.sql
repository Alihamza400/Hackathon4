-- Course Companion FTE - Phase 1 Production Schema (MySQL 8)
-- Generated: 2026-05-23
-- Target: Deterministic backend (no backend LLM dependencies)
--
-- Notes:
-- 1) Requires MySQL 8.0.16+ for CHECK constraints.
-- 2) Store all timestamps in UTC.
-- 3) Course content bodies live in Cloudflare R2; this schema stores metadata, indexes, and learner state.

SET NAMES utf8mb4;
SET time_zone = '+00:00';

CREATE DATABASE IF NOT EXISTS course_companion
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_0900_ai_ci;

USE course_companion;

-- =========================
-- 0) Access / Identity
-- =========================

CREATE TABLE IF NOT EXISTS users (
  id CHAR(36) NOT NULL,
  email VARCHAR(320) NOT NULL,
  password_hash VARCHAR(255) NOT NULL,
  full_name VARCHAR(120) NULL,
  status ENUM('active','blocked','deleted') NOT NULL DEFAULT 'active',
  email_verified_at TIMESTAMP NULL,
  last_login_at TIMESTAMP NULL,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (id),
  UNIQUE KEY uq_users_email (email),
  KEY idx_users_status (status),
  CHECK (email <> '')
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS refresh_tokens (
  id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
  user_id CHAR(36) NOT NULL,
  token_hash CHAR(64) NOT NULL,
  issued_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  expires_at TIMESTAMP NOT NULL,
  revoked_at TIMESTAMP NULL,
  user_agent VARCHAR(255) NULL,
  ip_address VARCHAR(45) NULL,
  PRIMARY KEY (id),
  UNIQUE KEY uq_refresh_tokens_hash (token_hash),
  KEY idx_refresh_tokens_user (user_id),
  KEY idx_refresh_tokens_expiry (expires_at),
  CONSTRAINT fk_refresh_tokens_user
    FOREIGN KEY (user_id) REFERENCES users(id)
    ON DELETE CASCADE
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS plans (
  id TINYINT UNSIGNED NOT NULL AUTO_INCREMENT,
  code VARCHAR(32) NOT NULL,
  name VARCHAR(64) NOT NULL,
  description VARCHAR(255) NULL,
  is_active BOOLEAN NOT NULL DEFAULT TRUE,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (id),
  UNIQUE KEY uq_plans_code (code)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS user_plan (
  user_id CHAR(36) NOT NULL,
  plan_id TINYINT UNSIGNED NOT NULL,
  starts_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  ends_at TIMESTAMP NULL,
  source ENUM('signup_default','admin','payment','promo') NOT NULL DEFAULT 'signup_default',
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (user_id),
  KEY idx_user_plan_plan (plan_id),
  KEY idx_user_plan_ends_at (ends_at),
  CONSTRAINT fk_user_plan_user
    FOREIGN KEY (user_id) REFERENCES users(id)
    ON DELETE CASCADE,
  CONSTRAINT fk_user_plan_plan
    FOREIGN KEY (plan_id) REFERENCES plans(id)
    ON DELETE RESTRICT
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS features (
  id SMALLINT UNSIGNED NOT NULL AUTO_INCREMENT,
  code VARCHAR(64) NOT NULL,
  name VARCHAR(120) NOT NULL,
  description VARCHAR(255) NULL,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (id),
  UNIQUE KEY uq_features_code (code)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS plan_features (
  plan_id TINYINT UNSIGNED NOT NULL,
  feature_id SMALLINT UNSIGNED NOT NULL,
  is_enabled BOOLEAN NOT NULL DEFAULT TRUE,
  daily_limit INT UNSIGNED NULL,
  monthly_limit INT UNSIGNED NULL,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (plan_id, feature_id),
  CONSTRAINT fk_plan_features_plan
    FOREIGN KEY (plan_id) REFERENCES plans(id)
    ON DELETE CASCADE,
  CONSTRAINT fk_plan_features_feature
    FOREIGN KEY (feature_id) REFERENCES features(id)
    ON DELETE CASCADE,
  CHECK (daily_limit IS NULL OR daily_limit > 0),
  CHECK (monthly_limit IS NULL OR monthly_limit > 0)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS user_feature_usage_daily (
  user_id CHAR(36) NOT NULL,
  feature_id SMALLINT UNSIGNED NOT NULL,
  usage_date DATE NOT NULL,
  usage_count INT UNSIGNED NOT NULL DEFAULT 0,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (user_id, feature_id, usage_date),
  KEY idx_usage_daily_feature_date (feature_id, usage_date),
  CONSTRAINT fk_usage_daily_user
    FOREIGN KEY (user_id) REFERENCES users(id)
    ON DELETE CASCADE,
  CONSTRAINT fk_usage_daily_feature
    FOREIGN KEY (feature_id) REFERENCES features(id)
    ON DELETE CASCADE
) ENGINE=InnoDB;

-- =========================
-- 1) Course Catalog + R2 Mapping
-- =========================

CREATE TABLE IF NOT EXISTS courses (
  id CHAR(36) NOT NULL,
  slug VARCHAR(120) NOT NULL,
  title VARCHAR(255) NOT NULL,
  description TEXT NULL,
  grade_level VARCHAR(32) NULL,
  language_code CHAR(8) NOT NULL DEFAULT 'en',
  version_label VARCHAR(32) NOT NULL DEFAULT 'v1',
  is_published BOOLEAN NOT NULL DEFAULT TRUE,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (id),
  UNIQUE KEY uq_courses_slug (slug),
  KEY idx_courses_published (is_published)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS modules (
  id CHAR(36) NOT NULL,
  course_id CHAR(36) NOT NULL,
  position INT UNSIGNED NOT NULL,
  title VARCHAR(255) NOT NULL,
  summary TEXT NULL,
  is_published BOOLEAN NOT NULL DEFAULT TRUE,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (id),
  UNIQUE KEY uq_modules_course_position (course_id, position),
  KEY idx_modules_course_published (course_id, is_published),
  CONSTRAINT fk_modules_course
    FOREIGN KEY (course_id) REFERENCES courses(id)
    ON DELETE CASCADE
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS lessons (
  id CHAR(36) NOT NULL,
  module_id CHAR(36) NOT NULL,
  position INT UNSIGNED NOT NULL,
  title VARCHAR(255) NOT NULL,
  objective_code VARCHAR(100) NOT NULL,
  est_minutes SMALLINT UNSIGNED NULL,
  is_published BOOLEAN NOT NULL DEFAULT TRUE,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (id),
  UNIQUE KEY uq_lessons_module_position (module_id, position),
  KEY idx_lessons_module_published (module_id, is_published),
  KEY idx_lessons_objective_code (objective_code),
  CONSTRAINT fk_lessons_module
    FOREIGN KEY (module_id) REFERENCES modules(id)
    ON DELETE CASCADE,
  CHECK (est_minutes IS NULL OR est_minutes > 0)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS lesson_assets (
  id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
  lesson_id CHAR(36) NOT NULL,
  asset_type ENUM('content_json','content_markdown','pdf','image','video','audio','supplement') NOT NULL,
  r2_bucket VARCHAR(128) NOT NULL,
  r2_key VARCHAR(1024) NOT NULL,
  content_sha256 CHAR(64) NULL,
  bytes_size BIGINT UNSIGNED NULL,
  mime_type VARCHAR(128) NULL,
  is_primary BOOLEAN NOT NULL DEFAULT FALSE,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (id),
  KEY idx_lesson_assets_lesson (lesson_id),
  KEY idx_lesson_assets_primary (lesson_id, asset_type, is_primary),
  KEY idx_lesson_assets_r2 (r2_bucket, r2_key(255)),
  CONSTRAINT fk_lesson_assets_lesson
    FOREIGN KEY (lesson_id) REFERENCES lessons(id)
    ON DELETE CASCADE
) ENGINE=InnoDB;

-- Curated deterministic fragments used for grounded Q&A (no retrieval generation at runtime).
CREATE TABLE IF NOT EXISTS content_fragments (
  id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
  lesson_id CHAR(36) NOT NULL,
  fragment_order INT UNSIGNED NOT NULL,
  fragment_title VARCHAR(255) NULL,
  fragment_text MEDIUMTEXT NOT NULL,
  source_anchor VARCHAR(255) NOT NULL,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (id),
  UNIQUE KEY uq_fragment_order (lesson_id, fragment_order),
  KEY idx_fragments_lesson (lesson_id),
  CONSTRAINT fk_fragments_lesson
    FOREIGN KEY (lesson_id) REFERENCES lessons(id)
    ON DELETE CASCADE
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS grounded_qa_pairs (
  id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
  lesson_id CHAR(36) NOT NULL,
  fragment_id BIGINT UNSIGNED NULL,
  question_text VARCHAR(1000) NOT NULL,
  question_normalized VARCHAR(1000) NOT NULL,
  answer_text TEXT NOT NULL,
  difficulty ENUM('easy','medium','hard') NOT NULL DEFAULT 'easy',
  is_active BOOLEAN NOT NULL DEFAULT TRUE,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (id),
  UNIQUE KEY uq_grounded_question_norm (lesson_id, question_normalized(255)),
  KEY idx_grounded_qa_lesson_active (lesson_id, is_active),
  KEY idx_grounded_qa_fragment (fragment_id),
  CONSTRAINT fk_grounded_qa_lesson
    FOREIGN KEY (lesson_id) REFERENCES lessons(id)
    ON DELETE CASCADE,
  CONSTRAINT fk_grounded_qa_fragment
    FOREIGN KEY (fragment_id) REFERENCES content_fragments(id)
    ON DELETE SET NULL
) ENGINE=InnoDB;

-- =========================
-- 2) Rule-Based Quiz System
-- =========================

CREATE TABLE IF NOT EXISTS quiz_questions (
  id CHAR(36) NOT NULL,
  lesson_id CHAR(36) NOT NULL,
  objective_code VARCHAR(100) NOT NULL,
  question_type ENUM('mcq_single','true_false','short_text') NOT NULL,
  difficulty ENUM('easy','medium','hard') NOT NULL,
  prompt TEXT NOT NULL,
  options_json JSON NULL,
  answer_key_json JSON NOT NULL,
  explanation_text TEXT NULL,
  points DECIMAL(6,2) NOT NULL DEFAULT 1.00,
  is_active BOOLEAN NOT NULL DEFAULT TRUE,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (id),
  KEY idx_quiz_questions_lesson (lesson_id),
  KEY idx_quiz_questions_objective (objective_code),
  KEY idx_quiz_questions_difficulty (difficulty),
  KEY idx_quiz_questions_active (is_active),
  CONSTRAINT fk_quiz_questions_lesson
    FOREIGN KEY (lesson_id) REFERENCES lessons(id)
    ON DELETE CASCADE,
  CHECK (points > 0)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS quiz_attempts (
  id CHAR(36) NOT NULL,
  user_id CHAR(36) NOT NULL,
  lesson_id CHAR(36) NOT NULL,
  started_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  submitted_at TIMESTAMP NULL,
  score DECIMAL(8,2) NOT NULL DEFAULT 0.00,
  max_score DECIMAL(8,2) NOT NULL DEFAULT 0.00,
  accuracy_pct DECIMAL(5,2) NOT NULL DEFAULT 0.00,
  attempt_status ENUM('in_progress','submitted','abandoned') NOT NULL DEFAULT 'in_progress',
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (id),
  KEY idx_quiz_attempts_user_submitted (user_id, submitted_at),
  KEY idx_quiz_attempts_lesson_submitted (lesson_id, submitted_at),
  KEY idx_quiz_attempts_status (attempt_status),
  CONSTRAINT fk_quiz_attempts_user
    FOREIGN KEY (user_id) REFERENCES users(id)
    ON DELETE CASCADE,
  CONSTRAINT fk_quiz_attempts_lesson
    FOREIGN KEY (lesson_id) REFERENCES lessons(id)
    ON DELETE CASCADE,
  CHECK (score >= 0),
  CHECK (max_score >= 0),
  CHECK (accuracy_pct >= 0 AND accuracy_pct <= 100)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS quiz_attempt_answers (
  attempt_id CHAR(36) NOT NULL,
  question_id CHAR(36) NOT NULL,
  answer_json JSON NOT NULL,
  is_correct BOOLEAN NOT NULL,
  points_awarded DECIMAL(8,2) NOT NULL DEFAULT 0.00,
  feedback_text VARCHAR(500) NULL,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (attempt_id, question_id),
  KEY idx_attempt_answers_question (question_id),
  CONSTRAINT fk_attempt_answers_attempt
    FOREIGN KEY (attempt_id) REFERENCES quiz_attempts(id)
    ON DELETE CASCADE,
  CONSTRAINT fk_attempt_answers_question
    FOREIGN KEY (question_id) REFERENCES quiz_questions(id)
    ON DELETE RESTRICT,
  CHECK (points_awarded >= 0)
) ENGINE=InnoDB;

-- =========================
-- 3) Progress Tracking
-- =========================

CREATE TABLE IF NOT EXISTS lesson_progress (
  user_id CHAR(36) NOT NULL,
  lesson_id CHAR(36) NOT NULL,
  status ENUM('not_started','in_progress','completed') NOT NULL DEFAULT 'not_started',
  progress_pct DECIMAL(5,2) NOT NULL DEFAULT 0.00,
  first_opened_at TIMESTAMP NULL,
  last_seen_at TIMESTAMP NULL,
  completed_at TIMESTAMP NULL,
  attempts_count INT UNSIGNED NOT NULL DEFAULT 0,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (user_id, lesson_id),
  KEY idx_lesson_progress_status (status),
  KEY idx_lesson_progress_last_seen (last_seen_at),
  CONSTRAINT fk_lesson_progress_user
    FOREIGN KEY (user_id) REFERENCES users(id)
    ON DELETE CASCADE,
  CONSTRAINT fk_lesson_progress_lesson
    FOREIGN KEY (lesson_id) REFERENCES lessons(id)
    ON DELETE CASCADE,
  CHECK (progress_pct >= 0 AND progress_pct <= 100)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS objective_progress (
  user_id CHAR(36) NOT NULL,
  objective_code VARCHAR(100) NOT NULL,
  mastery_score DECIMAL(5,2) NOT NULL DEFAULT 0.00,
  confidence_level ENUM('low','medium','high') NOT NULL DEFAULT 'low',
  last_evaluated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (user_id, objective_code),
  KEY idx_objective_progress_mastery (mastery_score),
  CONSTRAINT fk_objective_progress_user
    FOREIGN KEY (user_id) REFERENCES users(id)
    ON DELETE CASCADE,
  CHECK (mastery_score >= 0 AND mastery_score <= 100)
) ENGINE=InnoDB;

-- Optional lightweight event stream for analytics and auditability.
CREATE TABLE IF NOT EXISTS learner_events (
  id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
  user_id CHAR(36) NOT NULL,
  course_id CHAR(36) NULL,
  lesson_id CHAR(36) NULL,
  event_type ENUM('lesson_open','lesson_complete','quiz_start','quiz_submit','qa_ask','qa_resolve') NOT NULL,
  event_value_json JSON NULL,
  occurred_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (id),
  KEY idx_learner_events_user_time (user_id, occurred_at),
  KEY idx_learner_events_type_time (event_type, occurred_at),
  CONSTRAINT fk_learner_events_user
    FOREIGN KEY (user_id) REFERENCES users(id)
    ON DELETE CASCADE,
  CONSTRAINT fk_learner_events_course
    FOREIGN KEY (course_id) REFERENCES courses(id)
    ON DELETE SET NULL,
  CONSTRAINT fk_learner_events_lesson
    FOREIGN KEY (lesson_id) REFERENCES lessons(id)
    ON DELETE SET NULL
) ENGINE=InnoDB;

-- =========================
-- 4) Seed Data (Phase 1 baseline)
-- =========================

INSERT INTO plans (id, code, name, description, is_active)
VALUES
  (1, 'free', 'Free', 'Default free tier for core Phase 1 features', TRUE),
  (2, 'premium', 'Premium', 'Paid tier with hybrid features in later phases', TRUE)
ON DUPLICATE KEY UPDATE
  name = VALUES(name),
  description = VALUES(description),
  is_active = VALUES(is_active);

INSERT INTO features (id, code, name, description)
VALUES
  (1, 'content_delivery', 'Content Delivery', 'Access lesson/module/course content'),
  (2, 'navigation_api', 'Navigation API', 'Use module/lesson navigation endpoints'),
  (3, 'grounded_qa', 'Grounded Q&A', 'Ask deterministic grounded questions'),
  (4, 'rule_based_quiz', 'Rule-Based Quiz', 'Take deterministic quizzes and scoring'),
  (5, 'progress_tracking', 'Progress Tracking', 'Track completion and mastery'),
  (6, 'premium_hybrid_feature_1', 'Premium Hybrid Feature 1', 'Reserved for Phase 2'),
  (7, 'premium_hybrid_feature_2', 'Premium Hybrid Feature 2', 'Reserved for Phase 2')
ON DUPLICATE KEY UPDATE
  name = VALUES(name),
  description = VALUES(description);

INSERT INTO plan_features (plan_id, feature_id, is_enabled, daily_limit, monthly_limit)
VALUES
  (1, 1, TRUE, NULL, NULL),
  (1, 2, TRUE, NULL, NULL),
  (1, 3, TRUE, 200, NULL),
  (1, 4, TRUE, 50, NULL),
  (1, 5, TRUE, NULL, NULL),
  (1, 6, FALSE, NULL, NULL),
  (1, 7, FALSE, NULL, NULL),
  (2, 1, TRUE, NULL, NULL),
  (2, 2, TRUE, NULL, NULL),
  (2, 3, TRUE, NULL, NULL),
  (2, 4, TRUE, NULL, NULL),
  (2, 5, TRUE, NULL, NULL),
  (2, 6, TRUE, NULL, NULL),
  (2, 7, TRUE, NULL, NULL)
ON DUPLICATE KEY UPDATE
  is_enabled = VALUES(is_enabled),
  daily_limit = VALUES(daily_limit),
  monthly_limit = VALUES(monthly_limit);
