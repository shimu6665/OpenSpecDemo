# Design

## Context

动机见 [proposal.md](proposal.md)。当前应用是单进程 FastAPI 服务：`app/main.py` 在 lifespan 中建表并挂载 `auth`、`sentiment` 两个路由，另有 `/health`，文档页在 `/docs`。已存在的对外接口为 `POST /auth/register`、`POST /auth/login`、`GET /auth/me`（需 `Authorization: Bearer <token>`）、`POST /sentiment/analyze`（公开）。既有测试用 `TestClient` 直接调用接口，无任何前端资源。

约束：页面所需数据全部可由浏览器直接调用上述 JSON 接口获得，后端没有任何需要服务端注入的模板数据；项目依赖列表精简，不打算为界面引入 Node 工具链。

## Goals / Non-Goals

**Goals:**

- 用最小改动让两条能力链路在浏览器中可完整走通
- 页面与接口同源，避免引入 CORS 配置与跨域调试成本
- 页面结构清晰到可被后续正式前端直接参照或替换

**Non-Goals:**

- 不修改任何接口的请求/响应结构与状态码语义
- 不做视觉设计体系、响应式多端适配、国际化
- 不做前端自动化交互测试（不引入 Playwright/Cypress 或 JS 测试框架）
- 不做令牌自动续期、记住我、密码找回、账号注销

## Decisions

### 决策 1：用 `StaticFiles(html=True)` 挂载纯静态页面，而非模板引擎或独立前端工程

- **选择**：`app/static/` 存放 HTML/CSS/JS，`app/main.py` 通过 `app.mount("/ui", StaticFiles(directory=..., html=True), name="ui")` 暴露。
- **备选与放弃理由**：
  - Jinja2 模板：页面无服务端渲染数据，收益近乎为零，却要新增 `jinja2` 依赖与模板目录约定。
  - React + Vite：需要 Node 工具链、额外构建步骤、独立开发服务器与 CORS 配置，与"两个演示页面"的规模不匹配。
- **影响**：页面交互只能用原生 DOM API 与 `fetch`，无组件化复用能力，但页面数量少，可接受。

### 决策 2：资源目录与文件划分

```
app/static/
├── index.html        入口导航
├── register.html     注册页
├── login.html        登录页
├── me.html           个人页
├── sentiment.html    情感分析页
├── css/styles.css    统一基础样式
└── js/
    ├── api.js        公共：令牌读写、fetch 封装、错误归一化、校验常量
    ├── register.js
    ├── login.js
    ├── me.js
    └── sentiment.js
```

每页按固定顺序引入 `<script src="./js/api.js">` 后接本页脚本。因无打包器，公共代码以全局对象（如 `window.AppApi`）暴露，不采用 ES Module，避免 `file://` 与路径解析差异带来的调试问题。

### 决策 3：挂载在 `/ui` 前缀，根路径只做重定向

- **选择**：`GET /` 返回 302 到 `/ui/`；静态资源全部位于 `/ui/` 之下，页面内引用一律使用相对路径（`./css/styles.css`）。
- **理由**：把 `StaticFiles` 挂到 `/` 会接管所有未命中路径的兜底匹配，容易与后续新增路由、`/docs`、`/openapi.json` 的 404 行为纠缠；固定前缀让路由归属清晰，也让"哪些路径由后端提供"一眼可辨。
- **备注**：`html=True` 使 `/ui/` 命中 `index.html`，其余页面按文件名访问（如 `/ui/login.html`）。

### 决策 4：令牌保存在 `localStorage`，键名 `access_token`

- **备选与放弃理由**：
  - `sessionStorage`：关闭标签页即丢令牌，演示时分步操作容易失效。
  - HttpOnly Cookie：需要后端新增登录写 Cookie、鉴权读 Cookie 的逻辑，违反"不改接口"的约束。
- **缓解**：页面渲染用户输入或接口返回的文本一律用 `textContent`，不使用 `innerHTML`；页面不引入任何第三方脚本，压缩 XSS 面。

### 决策 5：校验与错误提示的职责划分

- 前端只拦截"提交前即可判定非法"的情况（用户名字符数、密码长度、文本空值与长度），提示文案与常量集中在 `js/api.js`，与后端 `app/schemas.py` 的取值保持一致。
- 其余一律以后端响应为准：2xx 走成功分支；非 2xx 时优先取响应体 `detail` 字符串，`detail` 为数组（FastAPI 422）时取其中第一条的 `msg`，无可用信息时回退为"请求失败（状态码 N）"；`fetch` 抛异常时提示网络异常。
- 每个请求期间按钮 `disabled` 并切换文案为处理中，`finally` 中恢复，保证失败后页面可继续操作。

### 决策 6：测试只覆盖"页面可访问且结构完整"

新增 `tests/test_ui.py`，用既有 `TestClient` 对 `/ui/`、`/ui/register.html`、`/ui/login.html`、`/ui/me.html`、`/ui/sentiment.html` 断言 200、`content-type` 为 `text/html`、响应体含该页关键元素（如注册页含 `id="register-form"`）。前端交互逻辑不写自动化测试，作为人工验收项。

## Risks / Trade-offs

- **静态目录缺失导致启动失败**：`StaticFiles` 在目录不存在时会在导入/启动阶段抛错 → 目录与页面随代码提交，并让测试用例覆盖 `/ui/` 可达性，缺失会立刻暴露。
- **`localStorage` 令牌的 XSS 暴露面** → 全站 `textContent` 渲染、无第三方脚本、无 `eval`；README 层面对"仅演示用途"给出提示。
- **静态资源被浏览器缓存导致改样式不生效** → 开发时用浏览器禁用缓存，或在资源引用后附加版本查询串；页面以相对路径引用，便于统一加版本号。
- **前端常量与后端校验规则各自维护、可能漂移** → 常量集中在一处，规格与 `app/schemas.py` 为唯一事实来源，改动时同步检查。
- **多页跳转 + 无状态管理，令牌失效时机不一致** → 所有需要鉴权的页面在 401 时统一清令牌并跳登录页，避免停留在半失效状态。

## Migration Plan

无需数据迁移。上线即部署：新增 `app/static/` 目录并在 `app/main.py` 增加静态挂载与根路径重定向，接口层零改动。回滚只需移除挂载与目录，既有的 `/auth/*`、`/sentiment/analyze` 与测试不受影响。
