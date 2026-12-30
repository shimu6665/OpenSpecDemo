# Proposal

## Why

项目目前只有 OpenSpec 规划目录，还没有任何应用代码。注册与登录是后续所有用户相关功能（鉴权、个人数据、权限控制）的基础，需要先建立一套最小可用的账号体系，让系统能够识别"谁在访问"。

## What Changes

- 新增用户注册能力：用户名 + 密码注册，用户名唯一，密码加盐哈希后存储。
- 新增用户登录能力：校验用户名与密码，成功后签发 JWT，失败返回统一错误。
- 新增受保护接口示例与 JWT 校验依赖，用于验证登录态可用。
- 新增 SQLite 持久化：用户表在首次启动时自动初始化。
- 明确不做：邮箱/手机验证、找回密码、第三方登录、角色权限体系、前端页面。本期只提供 JSON API。

## Capabilities

### New Capabilities

- `user-auth`: 用户账号体系的注册、登录与访问令牌校验行为，包括输入校验、唯一性约束、密码存储与错误响应规则。

### Modified Capabilities

<!-- 无既有能力被修改 -->

## Impact

- 新增应用代码：FastAPI 应用入口、用户数据访问层、认证工具、请求/响应模型、受保护接口。
- 新增依赖：`fastapi`、`uvicorn`、`PyJWT`；SQLite 使用 Python 标准库 `sqlite3`，密码哈希使用标准库 `hashlib.pbkdf2_hmac`。
- 新增数据库文件（运行期生成，不纳入版本管理）。
- 对外暴露 3 个接口：`POST /auth/register`、`POST /auth/login`、`GET /auth/me`。
