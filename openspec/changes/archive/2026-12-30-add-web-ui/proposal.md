# Proposal

## Why

用户注册登录与情感分析两个能力目前只提供 HTTP 接口，只能靠接口文档或命令行工具调用，非技术使用者无法直接验证功能是否可用。补一层可直接在浏览器中操作的页面，能让人在没有文档的情况下完成"注册 → 登录 → 查看个人信息"和"提交文本 → 看情感结论"的完整闭环，也为后续接入正式前端提供参照实现。

## What Changes

- 新增由 FastAPI 直接挂载的静态前端，入口为 `/ui/`，页面之间通过普通链接跳转
- 页面清单：入口导航页、注册页、登录页、个人页、情感分析页
- 页面通过浏览器原生 `fetch` 调用既有接口 `/auth/register`、`/auth/login`、`/auth/me`、`/sentiment/analyze`，**不新增、不修改任何后端接口**
- 登录成功后把访问令牌保存在浏览器本地存储；个人页凭令牌请求当前用户信息；退出登录清除令牌并回到登录页
- 前端只做即时输入校验与中文错误提示，最终校验与判定仍以后端为准
- 不引入前端构建工具、Node 工具链、模板引擎或第三方 JS 库；**不配置 CORS**（页面与接口同源）

## Capabilities

### New Capabilities

- `web-ui`: 浏览器端页面能力，覆盖静态页面挂载与导航、注册页、登录页、个人页与令牌生命周期、情感分析页、加载与错误反馈

### Modified Capabilities

无。本次不改变 `user-auth` 与 `sentiment-analysis` 的任何规格要求，前端只消费既有接口。

## Impact

- 代码：新增 `app/static/`（HTML、CSS、JS 资源）；`app/main.py` 增加静态目录挂载与入口跳转
- 测试：新增 `tests/test_ui.py`，校验各页面可被访问、返回 HTML 且包含关键元素
- 接口：`/auth/*` 与 `/sentiment/analyze` 行为不变；新增 `/ui/` 静态路由
- 依赖：无新增（仅 `fastapi` 自带的 `StaticFiles`）
- 运维配置：无新增环境变量，无 CORS 变更
