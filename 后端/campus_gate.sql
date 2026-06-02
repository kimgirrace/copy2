/*
 Navicat Premium Dump SQL

 Source Server         : kkkk
 Source Server Type    : MySQL
 Source Server Version : 80043 (8.0.43)
 Source Host           : localhost:3306
 Source Schema         : campus_gate

 Target Server Type    : MySQL
 Target Server Version : 80043 (8.0.43)
 File Encoding         : 65001

 Date: 01/06/2026 11:16:00
*/

SET NAMES utf8mb4;
SET FOREIGN_KEY_CHECKS = 0;

-- ----------------------------
-- Table structure for access_records
-- ----------------------------
DROP TABLE IF EXISTS `access_records`;
CREATE TABLE `access_records`  (
  `id` int NOT NULL AUTO_INCREMENT,
  `user_id` int NOT NULL COMMENT '用户ID',
  `user_name` varchar(50) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '用户姓名',
  `access_point` varchar(100) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '门禁点位',
  `result` varchar(20) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '结果：allowed/denied',
  `confidence` float NOT NULL COMMENT '置信度',
  `image_path` varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NULL DEFAULT NULL COMMENT '抓拍图片路径',
  `timestamp` datetime NOT NULL DEFAULT (now()) COMMENT '访问时间',
  PRIMARY KEY (`id`) USING BTREE,
  INDEX `user_id`(`user_id` ASC) USING BTREE,
  INDEX `ix_access_records_id`(`id` ASC) USING BTREE,
  CONSTRAINT `access_records_ibfk_1` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE RESTRICT ON UPDATE RESTRICT
) ENGINE = InnoDB AUTO_INCREMENT = 417 CHARACTER SET = utf8mb4 COLLATE = utf8mb4_unicode_ci ROW_FORMAT = Dynamic;

-- ----------------------------
-- Records of access_records
-- ----------------------------
INSERT INTO `access_records` VALUES (400, 33, '吴京', '主校门', 'allowed', 0.339684, NULL, '2026-05-30 17:56:29');
INSERT INTO `access_records` VALUES (401, 33, '吴京', '主校门', 'allowed', 0.337932, NULL, '2026-05-30 17:56:48');
INSERT INTO `access_records` VALUES (402, 37, '佟丽娅', '主校门', 'allowed', 0.511224, NULL, '2026-05-30 17:56:51');
INSERT INTO `access_records` VALUES (403, 61, '彭于晏', '主校门', 'allowed', 0.572788, NULL, '2026-05-30 17:57:23');
INSERT INTO `access_records` VALUES (404, 37, '佟丽娅', '主校门', 'allowed', 0.511224, NULL, '2026-05-30 17:57:26');
INSERT INTO `access_records` VALUES (405, 37, '佟丽娅', '主校门', 'allowed', 0.463198, NULL, '2026-05-30 17:57:29');
INSERT INTO `access_records` VALUES (406, 18, '赵丽颖', '主校门', 'allowed', 0.588699, NULL, '2026-05-30 17:57:35');
INSERT INTO `access_records` VALUES (407, 18, '赵丽颖', '主校门', 'allowed', 0.637389, NULL, '2026-05-30 17:57:38');
INSERT INTO `access_records` VALUES (408, 17, '迪丽热巴', '主校门', 'allowed', 0.577051, NULL, '2026-05-30 17:57:41');
INSERT INTO `access_records` VALUES (409, 17, '迪丽热巴', '主校门', 'allowed', 0.419867, NULL, '2026-05-30 17:57:44');
INSERT INTO `access_records` VALUES (410, 16, '杨紫', '主校门', 'allowed', 0.520081, NULL, '2026-05-30 17:57:47');
INSERT INTO `access_records` VALUES (411, 16, '杨紫', '主校门', 'allowed', 0.688449, NULL, '2026-05-30 17:57:50');
INSERT INTO `access_records` VALUES (412, 33, '吴京', '主校门', 'allowed', 0.559334, NULL, '2026-05-30 17:57:53');
INSERT INTO `access_records` VALUES (413, 61, '彭于晏', '主校门', 'denied', 0.569952, NULL, '2026-05-30 17:58:37');
INSERT INTO `access_records` VALUES (414, 37, '佟丽娅', '主校门', 'allowed', 0.511697, NULL, '2026-05-30 17:58:40');
INSERT INTO `access_records` VALUES (415, 61, '彭于晏', '主校门', 'denied', 0.517696, NULL, '2026-05-30 17:59:28');
INSERT INTO `access_records` VALUES (416, 61, '彭于晏', '主校门', 'allowed', 0.572788, NULL, '2026-05-30 17:59:44');

-- ----------------------------
-- Table structure for alarms
-- ----------------------------
DROP TABLE IF EXISTS `alarms`;
CREATE TABLE `alarms`  (
  `id` int NOT NULL AUTO_INCREMENT,
  `name` varchar(50) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '人员姓名',
  `alarm_type` varchar(50) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '告警类型：黑名单/陌生人/多次尝试',
  `location` varchar(100) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '地点',
  `status` varchar(20) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '状态：未处理/已处理/已忽略',
  `image_path` varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NULL DEFAULT NULL COMMENT '抓拍图片路径',
  `description` text CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NULL COMMENT '详细描述',
  `timestamp` datetime NOT NULL DEFAULT (now()) COMMENT '发生时间',
  `handled_at` datetime NULL DEFAULT NULL COMMENT '处理时间',
  `handled_by` varchar(50) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NULL DEFAULT NULL COMMENT '处理人',
  PRIMARY KEY (`id`) USING BTREE,
  INDEX `ix_alarms_id`(`id` ASC) USING BTREE
) ENGINE = InnoDB AUTO_INCREMENT = 208 CHARACTER SET = utf8mb4 COLLATE = utf8mb4_unicode_ci ROW_FORMAT = Dynamic;

-- ----------------------------
-- Records of alarms
-- ----------------------------
INSERT INTO `alarms` VALUES (205, '未知人员', '陌生人', '主校门', '未处理', NULL, '陌生人在 主校门 尝试进入', '2026-05-30 17:57:32', NULL, NULL);
INSERT INTO `alarms` VALUES (206, '彭于晏', '黑名单', '主校门', '未处理', NULL, '黑名单用户尝试进入: 21314532', '2026-05-30 17:58:37', NULL, NULL);
INSERT INTO `alarms` VALUES (207, '彭于晏', '黑名单', '主校门', '未处理', NULL, '黑名单用户尝试进入: 21314532', '2026-05-30 17:59:28', NULL, NULL);

-- ----------------------------
-- Table structure for users
-- ----------------------------
DROP TABLE IF EXISTS `users`;
CREATE TABLE `users`  (
  `id` int NOT NULL AUTO_INCREMENT,
  `name` varchar(50) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '姓名',
  `student_id` varchar(20) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '学号/工号',
  `role` varchar(20) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '角色：student/teacher/visitor',
  `gender` varchar(10) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NOT NULL COMMENT '性别',
  `is_allowed` tinyint(1) NOT NULL COMMENT '是否允许通行',
  `face_encoding` text CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NULL COMMENT '人脸特征向量(JSON)',
  `avatar_path` varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NULL DEFAULT NULL COMMENT '头像路径',
  `department` varchar(100) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NULL DEFAULT NULL COMMENT '院系/部门',
  `phone` varchar(20) CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci NULL DEFAULT NULL COMMENT '联系电话',
  `created_at` datetime NOT NULL DEFAULT (now()) COMMENT '创建时间',
  `updated_at` datetime NOT NULL DEFAULT (now()) COMMENT '更新时间',
  PRIMARY KEY (`id`) USING BTREE,
  UNIQUE INDEX `ix_users_student_id`(`student_id` ASC) USING BTREE,
  INDEX `ix_users_name`(`name` ASC) USING BTREE,
  INDEX `ix_users_id`(`id` ASC) USING BTREE
) ENGINE = InnoDB AUTO_INCREMENT = 63 CHARACTER SET = utf8mb4 COLLATE = utf8mb4_unicode_ci ROW_FORMAT = Dynamic;

-- ----------------------------
-- Records of users
-- ----------------------------
INSERT INTO `users` VALUES (4, '朱帅', '12121212121', 'student', '男', 1, NULL, 'known_faces\\4\\20260527_205649_1709108016329.jpg', NULL, NULL, '2026-05-27 20:56:49', '2026-05-27 20:56:49');
INSERT INTO `users` VALUES (6, '吴优', '111112323', 'student', '男', 1, NULL, 'known_faces\\6\\20260527_211154_IMG_20260527_210636.jpg', NULL, NULL, '2026-05-27 21:11:54', '2026-05-27 21:11:54');
INSERT INTO `users` VALUES (10, '朱帅', '1112222', 'student', '男', 1, NULL, 'known_faces\\10\\20260527_212436_IMG_20260527_210458.jpg', NULL, NULL, '2026-05-27 21:24:36', '2026-05-27 21:24:36');
INSERT INTO `users` VALUES (11, '吴优', '54545454545', 'student', '男', 1, NULL, 'known_faces\\11\\20260527_212946_IMG_20260527_212717.jpg', NULL, NULL, '2026-05-27 21:29:46', '2026-05-27 21:29:46');
INSERT INTO `users` VALUES (12, '张杰', '111122223333', 'visitor', '男', 0, NULL, 'known_faces\\12\\20260530_125625_IMG_20260530_124827.jpg', NULL, NULL, '2026-05-30 12:56:25', '2026-05-30 15:49:50');
INSERT INTO `users` VALUES (16, '杨紫', '1515151515', 'teacher', '女', 1, NULL, 'known_faces\\16\\20260530_125805_IMG_20260530_124949.jpg', NULL, NULL, '2026-05-30 12:58:05', '2026-05-30 12:58:05');
INSERT INTO `users` VALUES (17, '迪丽热巴', '1616161616', 'visitor', '女', 1, NULL, 'known_faces\\17\\20260530_125825_IMG_20260530_125015.jpg', NULL, NULL, '2026-05-30 12:58:25', '2026-05-30 12:58:25');
INSERT INTO `users` VALUES (18, '赵丽颖', '17171717', 'visitor', '女', 1, NULL, 'known_faces\\18\\20260530_125849_IMG_20260530_125047.jpg', NULL, NULL, '2026-05-30 12:58:49', '2026-05-30 12:58:49');
INSERT INTO `users` VALUES (33, '吴京', '151514141313', 'visitor', '男', 1, NULL, 'known_faces\\33\\20260530_163826_0_IMG_20260530_124910.jpg', NULL, NULL, '2026-05-30 16:38:26', '2026-05-30 16:38:26');
INSERT INTO `users` VALUES (34, '张译', '5232341425', 'visitor', '男', 1, NULL, 'known_faces\\34\\20260530_163849_0_IMG_20260530_124849.jpg', NULL, NULL, '2026-05-30 16:38:49', '2026-05-30 16:38:49');
INSERT INTO `users` VALUES (37, '佟丽娅', '414113233', 'visitor', '女', 1, NULL, 'known_faces\\37\\20260530_164516_0_IMG_20260530_125111.jpg', NULL, NULL, '2026-05-30 16:45:16', '2026-05-30 16:45:17');
INSERT INTO `users` VALUES (61, '彭于晏', '21314532', 'visitor', '男', 1, NULL, 'known_faces\\61\\20260530_175717_0_IMG_20260530_125130.jpg', NULL, NULL, '2026-05-30 17:57:16', '2026-05-30 17:59:39');
INSERT INTO `users` VALUES (62, '朱帅1', '2352352', 'student', '男', 1, NULL, 'known_faces\\62\\20260530_175908_0_1709108016329.jpg', NULL, NULL, '2026-05-30 17:59:08', '2026-05-30 17:59:08');

SET FOREIGN_KEY_CHECKS = 1;
