# Tasks

## 1. 静态资源骨架与公共脚本

- [x] 1.1 创建 `app/static/` 目录、`css/styles.css` 与 `js/api.js`；`api.js` 提供令牌读写（`localStorage` 键 `access_token`）、`fetch` 封装、错误归一化与校验常量（用户名 3–32、密码 ≥8、文本 ≤2000）。验证：`GET /ui/css/styles.css` 与 `GET /ui/js/api.js` 均返回 200 且内容类型正确
- [x] 1.2 在 `app/main.py` 以 `app.mount("/ui", StaticFiles(directory="app/static", html=True))` 挂载静态目录，并新增 `GET /` 返回重定向到 `/ui/`。验证：`TestClient` 请求 `/` 得到 3xx 且 `location` 指向 `/ui/`；`GET /health`、`/auth/register` 等既有路由行为不变
- [x] 1.3 新建 `tests/test_ui.py`，断言 `/ui/` 与 `css/styles.css`、`js/api.js` 可达且 `content-type` 正确。验证：`pytest tests/test_ui.py` 通过

## 2. 入口导航页与注册页

- [x] 2.1 编写 `app/static/index.html` 入口导航页，包含指向注册页、登录页、个人页、情感分析页的四个链接，并在未登录状态下可直接打开。验证：`GET /ui/` 响应体同时含 `register.html`、`login.html`、`me.html`、`sentiment.html`，并在 `tests/test_ui.py` 中新增该断言
- [x] 2.2 编写 `app/static/register.html` 与 `js/register.js`：前端拦截用户名/密码长度非法、提交 `POST /auth/register`、201 展示成功与去登录入口、409 原位展示"用户名已存在"并保留输入、请求期间禁用按钮。验证：浏览器中分别提交合法数据、已占用用户名、超短密码，三条分支表现符合预期
- [x] 2.3 在 `tests/test_ui.py` 增加注册页用例，断言页面 200 且含 `id="register-form"` 与用户名、密码输入框。验证：`pytest tests/test_ui.py -k register` 通过

## 3. 登录页与个人页

- [x] 3.1 编写 `app/static/login.html` 与 `js/login.js`：提交 `POST /auth/login`，200 时保存令牌并跳转 `me.html`，401 时展示后端提示且不写令牌，已有有效令牌打开登录页时直接跳个人页。验证：浏览器中用正确与错误凭据各登录一次，观察跳转与提示是否符合预期
- [x] 3.2 编写 `app/static/me.html` 与 `js/me.js`：携带 `Authorization: Bearer <token>` 调用 `GET /auth/me` 展示 `id` 与 `username`；无令牌或 401 时清除令牌并跳转登录页；提供退出登录按钮清除令牌后回到登录页。验证：浏览器中分别用有效令牌、手动删除令牌、手动写入伪造令牌三种情况打开个人页，行为符合预期
- [x] 3.3 在 `tests/test_ui.py` 增加登录页与个人页用例，断言两页 200 且分别含 `id="login-form"`、`id="profile"`。验证：`pytest tests/test_ui.py -k "login or me"` 通过

## 4. 情感分析页

- [x] 4.1 编写 `app/static/sentiment.html` 与 `js/sentiment.js`：提交 `POST /sentiment/analyze`（不携带令牌），空值与超过 2000 字符在提交前拦截并提示，成功时把 `label` 映射为正面/负面/中性并展示 `score`。验证：浏览器中在未登录状态下分别提交正面、负面、中性文本与空文本、超长文本，展示与提示符合预期
- [x] 4.2 在 `tests/test_ui.py` 增加情感分析页用例，断言页面 200 且含 `id="sentiment-form"`。验证：`pytest tests/test_ui.py -k sentiment` 通过

## 5. 集成验证

- [x] 5.1 运行全量测试 `pytest`，确认既有 34 个用例与新增 UI 用例全部通过。验证：命令退出码为 0 且无失败用例
- [x] 5.2 启动 `uvicorn app.main:app`，在浏览器完整走一遍"入口 → 注册 → 登录 → 个人页 → 退出登录 → 情感分析"，确认无 4xx/5xx 异常、无浏览器控制台脚本错误。验证：手工走查截图或直接观察，五个步骤均符合规格

## Workflow follow-up

- 变更实施并验证通过后归档：`openspec archive add-web-ui`，确认 `openspec/specs/web-ui/spec.md` 已生成。
