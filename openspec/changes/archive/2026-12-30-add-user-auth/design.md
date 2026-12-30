# Design

## Context

项目当前没有任何应用代码，也没有既有技术约束。已与用户确认的技术选型：Python + FastAPI、SQLite 存储、JWT 维持登录态。参见 [proposal.md](proposal.md) 了解动机，[spec.md](specs/user-auth/spec.md) 了解行为要求。

## Goals / Non-Goals

**Goals:**

- 用最小依赖实现注册、登录与令牌校验三个接口。
- 密码哈希、JWT 签发与校验的密钥和参数集中在一处，便于后续调整。
- 启动即可用：数据库表自动创建，无需额外迁移工具。

**Non-Goals:**

- 不做刷新令牌、令牌吊销/黑名单、多设备会话管理。
- 不做邮箱验证、找回密码、验证码、第三方登录。
- 不做前端页面与 CORS 配置；接口以 JSON 形式提供，供前端或客户端调用。

## Decisions

### 目录结构

```text
app/
  main.py        # FastAPI 实例与路由注册
  db.py          # SQLite 连接与建表
  security.py    # 密码哈希、JWT 签发与校验
  schemas.py     # Pydantic 请求/响应模型
  deps.py        # 当前用户依赖
  routers/auth.py
tests/
  test_auth.py
```

按功能分层而不是按框架分层，规模小、边界清晰；后续新增能力只需加 router。

### 存储：标准库 sqlite3

用 `sqlite3` + 参数化 SQL，不引入 SQLAlchemy。理由：需求只有单表 CRUD，SQLAlchemy 会带来不必要的抽象和依赖。连接在应用启动时创建（`check_same_thread=False`），并对用户名建 `UNIQUE` 索引；唯一性冲突以捕获 `sqlite3.IntegrityError` 处理，避免"先查后插"的竞态。数据库路径由环境变量 `DATABASE_PATH` 控制，默认 `app.db`。

**备选**：SQLAlchemy + Alembic —— 更适合表结构频繁演进，但当前收益不足。

### 密码哈希：PBKDF2-HMAC-SHA256

使用 `hashlib.pbkdf2_hmac`，每个用户独立随机 16 字节盐，迭代 600,000 次，存储格式 `pbkdf2_sha256$<iterations>$<salt_hex>$<hash_hex>`。校验时用 `hmac.compare_digest` 做常量时间比较。

**备选**：bcrypt/argon2 —— 安全性更好，但需要额外 C 依赖；PBKDF2 是标准库方案，符合"简单"目标。

### 令牌：PyJWT HS256

载荷为 `sub`（用户 ID 字符串）、`exp`（签发时间 + 24 小时）、`iat`。密钥取环境变量 `JWT_SECRET`，未设置时使用开发默认值并在日志中警告；生产部署必须显式设置。校验失败（签名错误、过期、格式错误）统一返回 401。

**备选**：Session Cookie —— 用户已确认使用 JWT；无状态令牌便于后续客户端接入。

### 接口与错误约定

- `POST /auth/register`：201 + `{id, username}`；重复用户名 409；字段非法由 Pydantic 返回 422。
- `POST /auth/login`：200 + `{access_token, token_type: "bearer", expires_in}`；凭据错误 401 + 统一文案。
- `GET /auth/me`：200 + `{id, username}`；缺少/无效令牌 401。
- 401 响应通过 `HTTPException(headers={"WWW-Authenticate": "Bearer"})` 返回，符合 HTTP 语义。

## Risks / Trade-offs

- [开发默认 JWT 密钥可能被带入生产] → 未设置 `JWT_SECRET` 时启动日志输出醒目警告，并在 README/部署说明中强调。
- [SQLite 写并发有限] → 当前为演示/小型项目，单进程 uvicorn 足够；后续可平滑替换为 PostgreSQL。
- [PBKDF2 600k 次迭代增加单次登录耗时] → 约几十毫秒，可接受；若压测显示瓶颈可下调迭代数并保持存储格式兼容。
- [无令牌吊销机制] → 令牌泄露只能等过期；本期接受，后续可加黑名单或短期令牌 + 刷新令牌。
- [未配置 CORS] → 纯 API 调用不受影响；接入浏览器前端时需单独配置。
