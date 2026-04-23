# 族谱APP设计文档

## 1. 项目概述

- **项目名称**: 家族树 (Family Tree)
- **项目类型**: 家庭内部族谱管理Web应用
- **核心功能**: 以树形结构展示家族成员信息，支持查看和编辑
- **目标用户**: 家庭成员（需白名单登录）

## 2. 技术架构

| 层级 | 技术选型 |
|------|----------|
| 前端 | React + TypeScript + Ant Design |
| 后端 | Python Flask |
| 数据库 | SQLite |
| 认证 | JWT Token |

## 3. 数据库设计

### 3.1 成员表 (family_members)

| 字段 | 类型 | 说明 |
|------|------|------|
| id | INTEGER | 主键，自增 |
| name | TEXT | 姓名，必填 |
| gender | TEXT | 性别（男/女），必填 |
| birth_year | INTEGER | 出生年份 |
| death_year | INTEGER | 去世年份，可为空 |
| description | TEXT | 生平描述 |
| photo_url | TEXT | 照片URL，最多1张 |
| parent_id | INTEGER | 父亲ID，外键关联自身 |
| spouse_id | INTEGER | 配偶ID，外键关联自身 |
| generation | INTEGER | 代数（1=祖父辈） |
| created_at | DATETIME | 创建时间 |
| updated_at | DATETIME | 更新时间 |

### 3.2 用户表 (users)

| 字段 | 类型 | 说明 |
|------|------|------|
| id | INTEGER | 主键，自增 |
| username | TEXT | 用户名（白名单），唯一 |
| password_hash | TEXT | 密码哈希 |
| created_at | DATETIME | 创建时间 |

## 4. API设计

### 4.1 认证接口

| 方法 | 路径 | 说明 |
|------|------|------|
| POST | /api/auth/login | 登录（白名单验证） |
| POST | /api/auth/logout | 登出 |
| GET | /api/auth/me | 获取当前用户 |

### 4.2 成员接口

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | /api/members | 获取所有成员 |
| GET | /api/members/:id | 获取单个成员详情 |
| POST | /api/members | 添加新成员 |
| PUT | /api/members/:id | 更新成员信息 |
| DELETE | /api/members/:id | 删除成员 |
| GET | /api/members/tree | 获取树形结构 |

### 4.3 文件上传

| 方法 | 路径 | 说明 |
|------|------|------|
| POST | /api/upload | 上传成员照片 |

## 5. 前端页面设计

### 5.1 页面结构

- **登录页** (`/login`) - 白名单登录
- **首页** (`/`) - 族谱树展示
- **成员详情页** (`/member/:id`) - 查看成员详情
- **成员编辑页** (`/member/edit/:id`) - 编辑成员
- **添加成员页** (`/member/add`) - 添加新成员

### 5.2 组件设计

| 组件 | 说明 |
|------|------|
| FamilyTree | 族谱树主组件，递归渲染 |
| MemberCard | 成员卡片，展示基础信息 |
| MemberForm | 成员表单（添加/编辑） |
| PhotoUploader | 照片上传组件 |
| LoginForm | 登录表单 |

## 6. 功能模块

### 6.1 认证模块
- 白名单登录机制
- JWT Token认证
- 密码加密存储

### 6.2 族谱浏览
- 树形结构展示
- 点击成员查看详情
- 缩放和平移功能

### 6.3 成员管理
- 添加新成员（选择父母、填写信息、上传照片）
- 编辑成员信息
- 删除成员（级联删除后代或保留）

### 6.4 搜索
- 按姓名搜索成员
- 搜索结果高亮显示

## 7. 安全设计

- 密码使用 bcrypt 加密
- JWT Token 过期时间 24小时
- CORS 配置允许前端访问
- 文件上传限制为图片类型

## 8. 验收标准

- [ ] 用户可以注册白名单账号并登录
- [ ] 族谱树正确展示5代家族关系
- [ ] 可以添加新成员并设置父母关系
- [ ] 可以上传1张照片
- [ ] 可以编辑和删除成员
- [ ] 可以搜索成员
- [ ] 界面美观易用
