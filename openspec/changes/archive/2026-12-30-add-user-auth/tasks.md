# Tasks

## 1. 项目骨架与依赖

- [x] 1.1 创建 `app/` 包与 `tests/` 目录结构（`main.py`、`db.py`、`security.py`、`schemas.py`、`deps.py`、`routers/auth.py`），验证 `python -c "import app"` 可导入
- [x] 1.2 编写 `requirements.txt`（fastapi、uvicorn、PyJWT、pytest、httpx）并安装，验证 `pip install -r requirements.txt` 成功
- [x] 1.3 添加 `.gitignore`（忽略 `__pycache__/`、`*.db`、`.env`）并添加 `.env.example` 列出 `JWT_SECRET`、`DATABASE_PATH`，验证运行期数据库文件不会进入版本控制

## 2. 数据层与安全工具

- [x] 2.1 实现 `app/db.py`：按 `DATABASE_PATH` 打开连接、启动时创建 `users` 表（id、username 唯一索引、password_hash、created_at），验证启动日志与表存在
- [x] 2.2 实现 `app/security.py` 的密码哈希与校验（PBKDF2-HMAC-SHA256、随机盐、常量时间比较），验证同一密码两次哈希结果不同且均可校验通过
- [x] 2.3 实现 `app/security.py` 的 JWT 签发与解析（HS256、24 小时过期、`JWT_SECRET` 未设置时输出警告），验证过期/篡改令牌解析失败
- [x] 2.4 为哈希与 JWT 编写 `tests/test_security.py`，验证 `pytest tests/test_security.py` 全部通过

## 3. 用户注册接口

- [x] 3.1 在 `app/schemas.py` 定义注册/登录请求与用户响应模型（用户名 3–32 字符、密码至少 8 位），验证非法输入返回 422
- [x] 3.2 实现 `POST /auth/register`：参数化插入、捕获唯一约束冲突返回 409、响应不含密码字段，验证 `tests/test_auth.py::test_register_*` 通过
- [x] 3.3 补充注册异常场景测试（重复用户名 409、用户名过长 422、密码过短 422），验证 `pytest tests/test_auth.py` 通过

## 4. 登录与令牌校验接口

- [x] 4.1 实现 `POST /auth/login`：校验凭据、失败统一返回 401 且不泄露用户是否存在，验证 `tests/test_auth.py::test_login_*` 通过
- [x] 4.2 实现 `app/deps.py` 的 Bearer 令牌依赖与 `GET /auth/me`，验证有效令牌返回用户信息、缺失/非法/过期令牌返回 401
- [x] 4.3 补充登录与令牌校验测试（错误密码 401、缺少字段 422、无令牌 401、伪造令牌 401），验证 `pytest tests/test_auth.py` 全部通过

## 5. 集成验证

- [x] 5.1 启动 `uvicorn app.main:app`，按注册 → 登录 → 携带令牌访问 `/auth/me` 的顺序手工验证完整链路
- [x] 5.2 运行 `openspec validate add-user-auth --strict`，验证无错误与警告

## Workflow follow-up

- 代码评审通过后归档变更，将 `user-auth` 规格合并进 `openspec/specs/`。
