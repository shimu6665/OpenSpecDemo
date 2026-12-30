# Tasks

## 1. 应用骨架与依赖

- [x] 1.1 检查 `app/main.py` 是否存在；若不存在则创建最小 FastAPI 应用入口（含 `/health` 返回 200），验证 `python -c "import app.main"` 成功
- [x] 1.2 在 `requirements.txt` 中补齐 `fastapi`、`uvicorn`、`pytest`、`httpx`（已存在则跳过重复项），验证 `pip install -r requirements.txt` 成功

## 2. 情感词典与分析引擎

- [x] 2.1 在 `app/sentiment.py` 定义正向词、负向词、否定词、强/弱程度副词常量，验证词表无重复且均为非空字符串
- [x] 2.2 实现最长匹配与掩码扫描，验证"非常好用"只按"好用"计分一次、不重复命中"好"
- [x] 2.3 实现否定与程度修饰规则（否定词前 4 字符窗口内反转并 ×0.5，程度词 ×1.5 或 ×0.6），验证"并不好用"输出负向
- [x] 2.4 实现 `analyze()` 的归一化、两位小数取整与中性阈值（|分值| < 0.10 输出 `neutral` 且 `0.00`），验证无情感词文本返回 `neutral`/`0.00`
- [x] 2.5 编写 `tests/test_sentiment.py` 覆盖正面、负面、否定、中性、重复分析一致性，验证 `pytest tests/test_sentiment.py` 通过

## 3. 分析接口

- [x] 3.1 在 `app/schemas.py` 增加 `SentimentRequest`（strip 后长度 1–2000）与 `SentimentResponse`，验证空白、缺失、超长输入均返回 422
- [x] 3.2 实现 `app/routers/sentiment.py` 的 `POST /sentiment/analyze` 并注册到应用，验证接口在无认证信息时返回 200
- [x] 3.3 编写接口测试覆盖成功分析、空白文本 422、缺字段 422、超长 422、携带无效令牌仍返回 200，验证 `pytest tests/test_sentiment.py` 全部通过

## 4. 集成验证

- [x] 4.1 启动 `uvicorn app.main:app`，用 curl 分别提交正面、负面、中性文本，验证返回的 `label` 与 `score` 符号一致
- [x] 4.2 运行 `pytest` 与 `openspec validate add-sentiment-analysis --strict`，验证全部通过且无警告

## Workflow follow-up

- 代码评审通过后归档变更，将 `sentiment-analysis` 规格合并进 `openspec/specs/`。
