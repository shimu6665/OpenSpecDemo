"""中文情感分析：基于词典与规则，仅使用标准库。"""

from dataclasses import dataclass
from typing import Literal

POSITIVE_WORDS = (
    "好用", "很好", "不错", "满意", "喜欢", "开心", "高兴", "愉快", "幸福", "舒服",
    "优秀", "精彩", "完美", "惊喜", "推荐", "值得", "靠谱", "稳定", "流畅", "清晰",
    "方便", "贴心", "专业", "高效", "感谢", "支持", "期待", "放心", "有用", "实用",
    "划算", "超值", "漂亮", "美味", "好看", "好听", "美好", "顺利", "成功", "友好",
    "热情", "耐心", "细致", "认真", "给力", "厉害", "强大", "出色", "惊艳", "赞美",
    "热爱", "温暖", "安心", "可靠", "简单", "快速", "及时", "超赞", "点赞", "物超所值",
    "值得信赖", "心满意足",
)

NEGATIVE_WORDS = (
    "差", "差劲", "糟糕", "失望", "讨厌", "恶心", "生气", "愤怒", "难过", "伤心",
    "痛苦", "焦虑", "担心", "害怕", "无聊", "难用", "卡顿", "崩溃", "闪退", "报错",
    "错误", "故障", "麻烦", "缓慢", "卡慢", "模糊", "刺眼", "难受", "不满", "投诉",
    "退款", "退货", "欺骗", "坑人", "虚假", "敷衍", "冷淡", "冷漠", "粗鲁", "无理",
    "后悔", "倒霉", "晦气", "失败", "垃圾", "烂", "废物", "不靠谱", "不稳定", "不专业",
    "不方便", "不值", "浪费", "亏损", "延误", "拖延", "破坏", "损害", "损失", "遗憾",
    "担忧", "糟糕透顶", "无法忍受", "敷衍了事",
)

NEGATION_WORDS = ("不", "没", "没有", "别", "无", "未", "毫无", "并不")
STRONG_DEGREE_WORDS = (
    "非常", "极其", "特别", "十分", "太", "很", "真的", "超级", "最", "绝对", "格外",
)
WEAK_DEGREE_WORDS = ("有点", "有些", "稍微", "稍稍", "略", "一点")

BASE_WEIGHT = 1.0
STRONG_DEGREE_MULTIPLIER = 1.5
WEAK_DEGREE_MULTIPLIER = 0.6
NEGATION_MULTIPLIER = 0.5
MODIFIER_WINDOW = 4
NORMALIZER = 3.0
NEUTRAL_THRESHOLD = 0.10

# 最长词优先，保证"好用"命中后不会被"好"重复计分
_ENTRIES = sorted(
    [(word, 1) for word in POSITIVE_WORDS] + [(word, -1) for word in NEGATIVE_WORDS],
    key=lambda entry: len(entry[0]),
    reverse=True,
)


@dataclass(frozen=True)
class Hit:
    start: int
    end: int
    word: str
    polarity: int
    weight: float


@dataclass(frozen=True)
class SentimentResult:
    label: Literal["positive", "negative", "neutral"]
    score: float


def _has_modifier(prefix: str, words: tuple[str, ...]) -> bool:
    return any(word in prefix for word in words)


def find_hits(text: str) -> list[Hit]:
    """从左到右做最长匹配，命中区间直接跳过，避免子串重复计分。"""
    hits: list[Hit] = []
    index = 0
    while index < len(text):
        matched = next(
            ((word, polarity) for word, polarity in _ENTRIES if text.startswith(word, index)),
            None,
        )
        if matched is None:
            index += 1
            continue

        word, polarity = matched
        prefix = text[max(0, index - MODIFIER_WINDOW):index]
        weight = BASE_WEIGHT
        if _has_modifier(prefix, STRONG_DEGREE_WORDS):
            weight *= STRONG_DEGREE_MULTIPLIER
        elif _has_modifier(prefix, WEAK_DEGREE_WORDS):
            weight *= WEAK_DEGREE_MULTIPLIER
        if _has_modifier(prefix, NEGATION_WORDS):
            polarity = -polarity
            weight *= NEGATION_MULTIPLIER

        hits.append(Hit(index, index + len(word), word, polarity, weight))
        index += len(word)
    return hits


def analyze(text: str) -> SentimentResult:
    raw = sum(hit.polarity * hit.weight for hit in find_hits(text))
    normalized = raw / NORMALIZER
    if abs(normalized) < NEUTRAL_THRESHOLD:
        return SentimentResult("neutral", 0.0)

    score = round(max(-1.0, min(1.0, normalized)), 2)
    label: Literal["positive", "negative"] = "positive" if score > 0 else "negative"
    return SentimentResult(label, score)
