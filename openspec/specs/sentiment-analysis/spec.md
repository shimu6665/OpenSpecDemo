# sentiment-analysis Specification

## Purpose

让调用方无需登录即可提交一段中文文本，获得该文本的情感倾向判断，作为评论、反馈等场景的轻量文本理解能力。

## Requirements

### Requirement: 情感分析接口

系统 SHALL 提供 `POST /sentiment/analyze` 接口，接收包含 `text` 字段的 JSON 请求，返回该文本的情感分析结果。该接口为公开接口，不要求登录或携带令牌。

#### Scenario: 分析一段正面文本
- **WHEN** 调用方提交"这个产品非常好用，我很喜欢"
- **THEN** 系统返回 200，`label` 为 `positive`

#### Scenario: 未登录调用
- **WHEN** 调用方未携带任何认证信息请求该接口
- **THEN** 系统正常返回分析结果，不返回 401

#### Scenario: 携带无效令牌调用
- **WHEN** 调用方携带过期或伪造的令牌请求该接口
- **THEN** 系统忽略该令牌并正常返回分析结果

### Requirement: 分析结果定义

系统 SHALL 在响应中返回 `label` 与 `score` 两个字段。`label` 只取 `positive`、`negative`、`neutral` 三者之一；`score` 为 -1.0 到 1.0 之间的数值，保留两位小数。`score` 大于 0 时 `label` 为 `positive`，小于 0 时为 `negative`，等于 0 时为 `neutral`。同一文本重复分析 MUST 返回相同结果。

#### Scenario: 返回字段完整
- **WHEN** 分析请求成功完成
- **THEN** 响应体包含 `label` 与 `score`，且取值满足上述范围与符号对应关系

#### Scenario: 结果可复现
- **WHEN** 同一段文本被连续分析两次
- **THEN** 两次返回的 `label` 与 `score` 完全一致

### Requirement: 情感判定规则

系统 SHALL 依据中文情感词、否定词与程度副词综合计算情感分值：否定词反转其后情感词的极性并削弱权重，程度副词增强其后情感词的权重；综合分值绝对值小于 0.10 时判定为 `neutral`，否则按分值符号判定为 `positive` 或 `negative`。

#### Scenario: 负面文本
- **WHEN** 调用方提交"服务太差了，非常失望"
- **THEN** 系统返回 `label` 为 `negative`，`score` 小于 0

#### Scenario: 含否定的正面表达
- **WHEN** 调用方提交"这个功能并不好用"
- **THEN** 系统返回 `label` 为 `negative`

#### Scenario: 无情感词的中性文本
- **WHEN** 调用方提交"今天下午三点开会"
- **THEN** 系统返回 `label` 为 `neutral`，`score` 为 0.00

### Requirement: 输入边界校验

系统 SHALL 拒绝空白文本和长度超过 2000 个字符的文本，并返回 422 与可读的错误说明；分析前去除首尾空白，去除后为空视为空白文本。

#### Scenario: 空白文本
- **WHEN** 调用方提交只包含空格或换行符的 `text`
- **THEN** 系统返回 422，不返回分析结果

#### Scenario: 缺少 text 字段
- **WHEN** 请求体不包含 `text` 字段
- **THEN** 系统返回 422，并指明 `text` 为必填

#### Scenario: 文本超长
- **WHEN** 调用方提交超过 2000 个字符的 `text`
- **THEN** 系统返回 422，并说明文本长度超限
