# -*- coding: utf-8 -*-
"""
中英文映射字典（全汉化核心模块）
================================

为大学生宿舍健身匹配系统提供全中文界面数据支撑，覆盖三类映射：

1. EQUIPMENT_MAP —— 器械（equipment）英文 → 中文
2. BODY_PART_MAP —— 训练部位（body_part）英文 → 中文
3. 动作名称（name）中文映射方案
   - NAME_MAP  : 精选高频动作的完整精确翻译（优先命中）
   - WORD_MAP  : 通用健身术语分词翻译表（translate_name 兜底）
   - get_chinese_name(): 统一入口，按 NAME_MAP → translate_name →
                         中文步骤提取 的顺序生成中文动作名，保证不残留英文。

设计原则：界面与数据展示不出现任何英文，所有英文字段均经本模块转为中文。
"""

import re

# ---------------------------------------------------------------------------
# 1. 器械映射（对应 data/exercises.json 的 equipment 字段，共 28 类）
# ---------------------------------------------------------------------------
EQUIPMENT_MAP = {
    "assisted":              "辅助器械",
    "band":                  "弹力带",
    "barbell":               "杠铃",
    "body weight":           "徒手/无器械",
    "bosu ball":             "波速球",
    "cable":                 "拉力器",
    "dumbbell":              "哑铃",
    "elliptical machine":    "椭圆机",
    "ez barbell":            "曲杆杠铃",
    "hammer":                "锤式器械",
    "kettlebell":            "壶铃",
    "leverage machine":      "杠杆器械",
    "medicine ball":         "药球",
    "olympic barbell":       "奥林匹克杠铃",
    "resistance band":       "阻力带",
    "roller":                "滚轮",
    "rope":                  "绳索",
    "skierg machine":        "划阻机",
    "sled machine":          "雪橇机",
    "smith machine":         "史密斯机",
    "stability ball":        "健身球",
    "stationary bike":       "动感单车",
    "stepmill machine":      "阶梯机",
    "tire":                  "轮胎",
    "trap bar":              "梯形杠",
    "upper body ergometer":  "上肢功率车",
    "weighted":              "负重",
    "wheel roller":          "轮式滚轮",
}

# ---------------------------------------------------------------------------
# 2. 训练部位映射（对应 body_part 字段，共 10 类）
# ---------------------------------------------------------------------------
BODY_PART_MAP = {
    "back":          "背部",
    "cardio":        "有氧",
    "chest":         "胸部",
    "lower arms":    "前臂",
    "lower legs":    "小腿",
    "neck":          "颈部",
    "shoulders":     "肩部",
    "upper arms":    "上臂",
    "upper legs":    "大腿",
    "waist":         "腰腹核心",
}

# ---------------------------------------------------------------------------
# 2.1 肌肉映射（对应 muscle_group / target 字段，覆盖全部去重值）
#     用于卡片展示"目标肌肉"时翻译，确保界面不出现英文肌肉名
# ---------------------------------------------------------------------------
MUSCLE_MAP = {
    "shoulders":            "肩部",
    "forearms":             "前臂",
    "biceps":               "二头肌",
    "triceps":              "三头肌",
    "hamstrings":           "腘绳肌",
    "quadriceps":           "股四头肌",
    "glutes":               "臀肌",
    "obliques":             "腹斜肌",
    "hip flexors":          "髋屈肌",
    "chest":                "胸部",
    "trapezius":            "斜方肌",
    "traps":                "斜方肌",
    "deltoids":             "三角肌",
    "delts":                "三角肌",
    "calves":               "小腿肌",
    "ankles":               "脚踝",
    "core":                 "核心",
    "lower back":           "下背部",
    "rotator cuff":         "肩袖",
    "soleus":               "比目鱼肌",
    "rhomboids":            "菱形肌",
    "wrist flexors":        "腕屈肌",
    "latissimus dorsi":     "背阔肌",
    "abdominals":           "腹直肌",
    "ankle stabilizers":    "脚踝稳定肌",
    "upper back":           "上背部",
    "wrist extensors":      "腕伸肌",
    "lats":                 "背阔肌",
    "wrists":               "手腕",
    "hands":                "手",
    "abs":                  "腹肌",
    "pectorals":            "胸肌",
    "quads":                "股四头肌",
    "cardiovascular system":"心血管系统",
    "spine":                "脊柱",
    "adductors":            "内收肌",
    "serratus anterior":    "前锯肌",
    "abductors":            "外展肌",
    "levator scapulae":     "肩胛提肌",
    "rear deltoids":        "后三角肌",
    "brachialis":           "肱肌",
    "back":                 "背部",
    "feet":                 "双脚",
    "upper chest":          "上胸部",
    "sternocleidomastoid":  "胸锁乳突肌",
    "groin":                "腹股沟",
    "grip muscles":         "抓握肌",
    "lower abs":            "下腹",
    "inner thighs":         "大腿内侧",
    "shins":                "小腿前侧",
}

# ---------------------------------------------------------------------------
# 3. 动作名称（name）中文映射方案
# ---------------------------------------------------------------------------

# 3.1 精选高频动作完整翻译：命中即返回，保证最常见动作的翻译最准确
NAME_MAP = {
    "dumbbell biceps curl":              "哑铃二头肌弯举",
    "barbell biceps curl":               "杠铃二头肌弯举",
    "dumbbell triceps extension":        "哑铃三头肌伸展",
    "dumbbell shoulder press":           "哑铃肩部推举",
    "dumbbell chest press":              "哑铃平板卧推",
    "dumbbell row":                      "哑铃划船",
    "barbell row":                       "杠铃划船",
    "dumbbell lateral raise":            "哑铃侧平举",
    "dumbbell front raise":              "哑铃前平举",
    "dumbbell squat":                    "哑铃深蹲",
    "dumbbell lunge":                    "哑铃弓步蹲",
    "barbell squat":                     "杠铃深蹲",
    "barbell deadlift":                  "杠铃硬拉",
    "dumbbell bench press":              "哑铃平板卧推",
    "barbell bench press":               "杠铃平板卧推",
    "incline dumbbell press":            "上斜哑铃推举",
    "decline dumbbell press":            "下斜哑铃推举",
    "cable biceps curl":                 "拉力器二头肌弯举",
    "cable triceps extension":           "拉力器三头肌伸展",
    "cable row":                         "拉力器划船",
    "cable lateral raise":               "拉力器侧平举",
    "kettlebell swing":                  "壶铃摇摆",
    "kettlebell squat":                 "壶铃深蹲",
    "kettlebell deadlift":              "壶铃硬拉",
    "band biceps curl":                  "弹力带二头肌弯举",
    "band lateral raise":                "弹力带侧平举",
    "plank":                             "平板支撑",
    "side plank":                        "侧平板支撑",
    "crunch":                            "卷腹",
    "sit-up":                            "仰卧起坐",
    "push-up":                           "俯卧撑",
    "pull-up":                           "引体向上",
    "dumbbell hip thrust":               "哑铃臀推",
    "glute bridge":                      "臀桥",
    "calf raise":                        "提踵",
    "leg press":                         "腿举",
    "leg extension":                     "腿屈伸",
    "leg curl":                          "腿弯举",
    "seated leg curl":                   "坐姿腿弯举",
    "standing calf raise":               "站姿提踵",
    "romanian deadlift":                 "罗马尼亚硬拉",
    "russian twist":                     "俄罗斯转体",
    "bicycle crunch":                    "自行车卷腹",
    "v-up":                              "V字起身",
    "mountain climber":                  "登山跑",
    "burpee":                            "波比跳",
    "jump squat":                       "跳跃深蹲",
    "alternate forward lunge":           "交替前弓步",
    "astride jumps":                     "分腿开合跳",
    "back and forth step":               "前后踏步",
    "bear crawl":                        "熊爬",
    "jack burpee":                       "开合波比",
    "jack jump":                         "开合跳",
    "skater hops":                       "滑冰跳",
    "ski step":                          "滑雪步",
    "star jump":                         "星星跳",
    "band horizontal pallof press":      "弹力带水平帕洛夫推举",
    "band vertical pallof press":        "弹力带垂直帕洛夫推举",
}

# 3.2 通用健身术语分词翻译表：translate_name 据此将 name 拆分翻译。
#     按类别组织，key 统一小写，覆盖数据中全部高频词汇。
WORD_MAP = {
    # —— 器械类 ——
    "dumbbell":            "哑铃",
    "barbell":             "杠铃",
    "cable":               "拉力器",
    "kettlebell":          "壶铃",
    "band":                "弹力带",
    "resistance band":     "阻力带",
    "ball":                "球",
    "stability ball":      "健身球",
    "bosu ball":           "波速球",
    "medicine ball":       "药球",
    "bench":               "训练凳",
    "smith":               "史密斯机",
    "smith machine":       "史密斯机",
    "lever":               "杠杆",
    "leverage machine":    "杠杆器械",
    "rope":                "绳索",
    "hammer":              "锤式",
    "trap bar":            "梯形杠",
    "ez barbell":          "曲杆杠铃",
    "olympic barbell":     "奥林匹克杠铃",
    "tire":                "轮胎",
    "roller":              "滚轮",
    "wheel roller":        "轮式滚轮",
    "assisted":            "辅助",
    "weighted":            "负重",
    "machine":             "器械",

    # —— 动作模式类 ——
    "curl":                "弯举",
    "press":               "推举",
    "row":                 "划船",
    "raise":               "抬举",
    "extension":           "伸展",
    "flexion":             "屈曲",
    "push":                "推",
    "pull":                "拉",
    "fly":                 "飞鸟",
    "squat":               "深蹲",
    "lunge":               "弓步蹲",
    "deadlift":            "硬拉",
    "crunch":              "卷腹",
    "sit-up":              "仰卧起坐",
    "sit up":              "仰卧起坐",
    "push-up":             "俯卧撑",
    "push up":             "俯卧撑",
    "pull-up":             "引体向上",
    "pull up":             "引体向上",
    "plank":               "平板支撑",
    "dip":                 "臂屈伸",
    "swing":               "摇摆",
    "thrust":              "推顶",
    "bridge":              "桥式",
    "step":                "踏步",
    "jump":                "跳跃",
    "kick":                "踢腿",
    "march":               "踏步",
    "throw":               "抛掷",
    "rotation":            "旋转",
    "rotate":              "旋转",
    "hold":                "保持",
    "lift":                "提举",
    "walk":                "行走",

    # —— 姿势类 ——
    "standing":            "站姿",
    "seated":              "坐姿",
    "lying":               "卧姿",
    "prone":               "俯卧",
    "supine":              "仰卧",
    "incline":             "上斜",
    "decline":             "下斜",
    "flat":                "平板",
    "on":                  "在",
    "with":                "用",
    "over":                "过顶",

    # —— 方向与数量 ——
    "one":                 "单",
    "two":                 "双",
    "single":              "单",
    "double":              "双",
    "alternate":           "交替",
    "alternating":         "交替",
    "reverse":             "反向",
    "lateral":             "侧向",
    "side":                "侧",
    "front":               "前",
    "rear":                "后",
    "overhead":            "过顶",
    "up":                  "上举",
    "down":                "下放",
    "close":               "窄握",
    "wide":                "宽握",
    "overhand":            "正握",
    "underhand":           "反握",
    "neutral":             "中立",
    "cross":               "交叉",
    "v":                   "V字",

    # —— 握法类 ——
    "grip":                "握",
    "close grip":          "窄握",
    "wide grip":           "宽握",
    "reverse grip":        "反握",
    "overhand grip":       "正握",
    "underhand grip":      "反握",
    "neutral grip":        "中立握",
    "v-grip":              "V字握",

    # —— 身体部位类 ——
    "arm":                 "手臂",
    "arms":                "手臂",
    "leg":                 "腿",
    "legs":                "腿",
    "chest":               "胸部",
    "back":                "背部",
    "shoulder":            "肩部",
    "shoulders":           "肩部",
    "triceps":             "三头肌",
    "biceps":              "二头肌",
    "calf":                "小腿",
    "abs":                 "腹肌",
    "ab":                  "腹肌",
    "core":                "核心",
    "hip":                 "髋部",
    "glute":               "臀肌",
    "glutes":              "臀肌",
    "wrist":               "手腕",
    "forearm":             "前臂",
    "upper arm":           "上臂",
    "lower arm":           "前臂",
    "upper leg":           "大腿",
    "lower leg":           "小腿",
    "neck":                "颈部",
    "thigh":               "大腿",
    "ankle":               "脚踝",
    "knee":                "膝盖",
    "deltoid":             "三角肌",

    # —— 通用/其他 ——
    "exercise":            "动作",
    "stretch":             "拉伸",
    "stretching":          "拉伸",
    "warm-up":             "热身",
    "warmup":              "热身",
    "cool-down":           "放松",
    "male":                "",
    "female":              "",

    # —— 补充术语（提升动作名分词翻译覆盖率） ——
    "bent":                "屈身",
    "pulldown":            "下拉",
    "preacher":            "牧师凳",
    "straight":            "直",
    "twist":               "扭转",
    "floor":               "地面",
    "ez":                  "曲杆",
    "kneeling":            "跪姿",
    "stability":           "稳定",
    "bar":                 "杠",
    "pullover":            "臂上拉",
    "high":                "高",
    "bicep":               "二头肌",
    "bodyweight":          "自重",
    "concentration":       "集中",
    "tricep":              "三头肌",
    "sled":                "雪橇",
    "hanging":             "悬垂",
    "full":                "全",
    "shrug":               "耸肩",
    "delt":                "三角肌",
    "split":               "分腿",
    "wall":                "墙",
    "clean":               "翻站",
    "head":                "头",
    "behind":              "后",
    "upright":             "直立",
    "kickback":            "反踢",
    "toe":                 "脚尖",
    "parallel":            "平行",
    "twisting":            "扭转",
    "military":            "军式",
    "pushdown":            "下压",
    "lat":                 "背阔肌",
    "hands":               "双手",
    "touch":               "触",
    "knees":               "双膝",
    "chin-up":             "正握上拉",
    "chin up":             "正握上拉",
    "narrow":              "窄",
    "v-bar":               "V字杠",
    "v bar":               "V字杠",
    "run":                 "跑",
    "resistance":          "阻力",
    "russian":             "俄罗斯",
    "hamstring":           "腘绳肌",
    "reverse-grip":        "反握",
    "reverse grip":        "反握",
    "body":                "身体",
    "inverse":             "倒置",
    "forward":             "前",
    "support":             "支撑",
    "lower":               "下",
    "bend":                "弯",
    "towel":               "毛巾",
    "step-up":             "上台阶",
    "step up":             "上台阶",
    "morning":             "晨起",
    "snatch":              "抓举",
    "palms":               "手掌",
    "bosu":                "波速",
    "inner":               "内侧",
    "sit":                 "坐",
    "spider":              "蜘蛛",
    "inverted":            "倒置",
    "suspended":           "悬吊",
    "bike":                "车",
    "air":                 "空中",
    "the":                 "",
    "and":                 "",
    "to":                  "",
    "pov":                 "",
    "good morning":        "晨起弯腰",
    "upright row":         "直立划船",
}


# ---------------------------------------------------------------------------
# 翻译核心逻辑
# ---------------------------------------------------------------------------

# 编译分词正则：按短语长度降序匹配，保证 "close grip" 优先于 "close"。
# 每个短语两侧加词边界 \b，确保单字母键（如 "v"→"V字"）只匹配独立单词，
# 不会误命中 "move" 中的 "v" 等子串，避免产生垃圾字符。
_PHRASE_PATTERN = re.compile(
    "|".join(r"\b" + re.escape(p) + r"\b" for p in sorted(WORD_MAP, key=len, reverse=True)),
    re.IGNORECASE,
)


def translate_name(name: str) -> str:
    """
    将英文动作名称拆分为通用健身术语并翻译为中文。

    策略：
      1. 按 WORD_MAP 中的短语（长优先、带词边界）整体替换为中文；
      2. 第一步已翻译全部词库词条，剩余残留的英文字母串均为未识别词，
         直接清空，避免对第一步插入的字母（如「V字」中的 V）二次翻译；
      3. 清理多余空格、连字符与下划线，保留数字与斜杠（如 "3/4"）。

    Args:
        name: 英文动作名称，如 "dumbbell biceps curl"。

    Returns:
        中文动作名称，如 "哑铃二头肌弯举"。
    """
    if not name:
        return ""

    text = name.strip().lower()
    # 连字符统一转为空格，便于多词短语（如 close-grip / wide-grip）整体匹配
    text = text.replace("-", " ")

    # 分词扫描：用 finditer 找出所有词库短语并替换为中文；
    # 短语之间的间隙若含英文字母（未识别词）则丢弃，否则保留（数字/标点/空格）。
    # 翻译结果（如「V字」）直接拼入结果，永不被二次处理，避免字母被误删或双重替换。
    parts = []
    pos = 0
    for m in _PHRASE_PATTERN.finditer(text):
        gap = text[pos:m.start()]
        if not re.search(r"[A-Za-z]", gap):
            parts.append(gap)
        parts.append(WORD_MAP[m.group(0).lower()])
        pos = m.end()
    # 末尾间隙
    gap = text[pos:]
    if not re.search(r"[A-Za-z]", gap):
        parts.append(gap)
    text = "".join(parts)

    # 清理。中文名不需要连字符/下划线；半角括号转全角更符合中文排版；
    # 移除括号内为空的成对括号；合并多余空格。
    text = text.replace("-", "").replace("_", "")
    text = text.replace("(", "（").replace(")", "）")
    text = re.sub(r"\s+", "", text)
    text = re.sub(r"（\s*）", "", text)  # 移除空括号，如 (male) 被清空后残留的（）
    return text.strip()


# 指令性开头词：以这些词开头的文本是动作指导步骤，绝不能作为动作名称展示。
# 仅保留真正的指令性副词/动词，避免误杀「俯卧撑」「坐姿深蹲」「仰卧起坐」等合法复合名。
_INSTRUCTIONAL_PREFIXES = (
    "首先", "平躺", "站立", "双脚", "双手", "双膝", "从", "保持",
    "慢慢", "缓慢", "将", "把", "重复", "继续", "换",
)


def _is_valid_name(text: str) -> bool:
    """
    判断文本是否可作为动作名称。

    要求：非空、含中文、字数不超过 12、不以指令性词汇（首先/平躺/站立…）开头，
    避免把指导步骤当成动作名称。
    """
    if not text or not re.search(r"[一-鿿]", text):
        return False
    if len(text) > 12:
        return False
    for prefix in _INSTRUCTIONAL_PREFIXES:
        if text.startswith(prefix):
            return False
    return True


def _reorganize_name(exercise: dict, translated: str) -> str:
    """
    重组策略：主练肌肉 + 器械 + 动作类型，动态生成简短专业的中文名。

    用于翻译提取被判定为失败时（如带 v.2 版本后缀、无法直接翻译的词）。
    例如 barbell split squat v.2：主练股四头肌、器械杠铃、动作分腿深蹲，
    组合为「杠铃股四头肌分腿深蹲」。
    """
    target_cn = get_muscle_cn(exercise.get("target", ""))
    equipment_cn = get_equipment_cn(exercise.get("equipment", ""))

    # 动作类型：从翻译结果中剔除器械词与肌肉词，提取动作动词部分
    action_type = translated
    for word in (equipment_cn, target_cn):
        if word and word in action_type:
            action_type = action_type.replace(word, "")
    action_type = re.sub(r"[\s，、；：。\.\-/（）()]+", "", action_type).strip()
    if not action_type:
        action_type = "训练"

    # 组装：器械 + 主练 + 动作（去重）
    parts = []
    for part in (equipment_cn, target_cn, action_type):
        if part and part not in parts:
            parts.append(part)
    return "".join(parts)


def get_chinese_name(exercise: dict) -> str:
    """
    生成动作的中文名称，统一入口。

    优先级：
      1. NAME_MAP 精确命中（精选高频动作，翻译最准）；
      2. translate_name 分词翻译（先去除 v.2 / v.1 等版本后缀）；
      3. 短名优化：翻译结果 ≤2 字时加部位前缀（「跑」→「小腿跑」）；
      4. 翻译结果无效（指令性开头、过长、残留英文、为空）时，使用
         「主练肌肉 + 器械 + 动作类型」重组策略生成专业名称；
      5. 截断兜底：取有效信息前 8 字 + "动作"；
      6. 最终保底：肌肉 + 训练 / 动作{id}。

    绝不返回以「首先 / 平躺 / 站立」等指令性词汇开头、或像一句话的文本作为名称。
    英文原名由界面作为副标题单独展示，此处只生成纯中文名称。

    Args:
        exercise: 单条动作记录（dict）。

    Returns:
        纯中文动作名称，专业、简短、无歧义。
    """
    name = exercise.get("name", "")
    # 去除版本后缀（v.2 / v. 2 / v2 等，出现在任意位置），仅用于翻译；英文副标题仍展示原始 name
    name_clean = re.sub(r"\s*[vV]\.?\s*\d+", "", name).strip() or name

    body_part_cn = get_body_part_cn(exercise.get("body_part", ""))
    target_cn = get_muscle_cn(exercise.get("target", ""))
    group_cn = get_muscle_cn(exercise.get("muscle_group", ""))

    # 1. 精确命中（原始名与清洗后名都尝试）
    for key in (name.lower(), name_clean.lower()):
        if key in NAME_MAP:
            return NAME_MAP[key]

    # 2. 分词翻译（用清洗后的名字，规避版本后缀干扰）
    translated = translate_name(name_clean)

    # 候选中文名：translate_name 已丢弃未识别英文，结果中最多含「V字」术语的字母 V，
    # 故只要含中文即可作为候选（V字 属标准中文术语，予以保留）。
    candidate = translated if (translated and re.search(r"[一-鿿]", translated)) else ""

    # 3. 短名优化：翻译结果有效且 ≤2 字时，加部位前缀消除歧义
    if candidate and _is_valid_name(candidate):
        if len(candidate) <= 2 and body_part_cn:
            if not candidate.startswith(body_part_cn):
                return f"{body_part_cn}{candidate}"
            return candidate
        return candidate

    # 4. 翻译无效（指令性开头 / 过长 / 残留英文 / 为空）→ 重组策略
    reorganized = _reorganize_name(exercise, translated)
    if reorganized and _is_valid_name(reorganized):
        return reorganized

    # 5. 截断兜底：取有效信息前 8 字 + "动作"
    simple = re.sub(r"[\s，、；：。\.\-/（）()]+", "", candidate or translated or "")
    if simple and len(simple) > 8:
        simple = simple[:8]
    if simple and _is_valid_name(simple):
        return f"{simple}动作"

    # 6. 最终保底：肌肉 + 训练
    muscle_cn = target_cn or group_cn
    if muscle_cn:
        return f"{muscle_cn}训练"

    return f"动作{exercise.get('id', '')}"


# ---------------------------------------------------------------------------
# 便捷查询函数
# ---------------------------------------------------------------------------

def get_equipment_cn(equipment: str) -> str:
    """器械英文 → 中文，未命中则原样返回（理论上数据已全覆盖）。"""
    return EQUIPMENT_MAP.get(equipment, equipment)


def get_body_part_cn(body_part: str) -> str:
    """训练部位英文 → 中文，未命中则原样返回。"""
    return BODY_PART_MAP.get(body_part, body_part)


def get_muscle_cn(muscle: str) -> str:
    """肌肉英文 → 中文，未命中则原样返回。"""
    return MUSCLE_MAP.get(muscle, muscle)


def get_secondary_muscles_cn(muscles: list) -> str:
    """
    协同肌肉列表英文 → 中文，用「、」连接。

    Args:
        muscles: 协同肌肉英文列表，如 ["hip flexors", "lower back"]。

    Returns:
        中文协同肌肉字符串；空列表返回空字符串。
    """
    if not muscles:
        return ""
    translated = [get_muscle_cn(m) for m in muscles if m]
    return "、".join(translated)


def localize_exercise(exercise: dict) -> dict:
    """
    将单条动作记录本地化为全中文版本，供 Streamlit 界面直接展示。

    在原记录基础上追加中文字段，不修改原始英文字段，方便后续匹配逻辑复用。

    Returns:
        含中文字段的字典副本。
    """
    en = dict(exercise)
    en["name_cn"] = get_chinese_name(exercise)
    en["equipment_cn"] = get_equipment_cn(exercise.get("equipment", ""))
    en["body_part_cn"] = get_body_part_cn(exercise.get("body_part", ""))
    # 肌肉字段汉化，供卡片展示"目标肌肉"使用
    en["muscle_group_cn"] = get_muscle_cn(exercise.get("muscle_group", ""))
    en["target_cn"] = get_muscle_cn(exercise.get("target", ""))
    # 协同肌肉汉化，供卡片展示"协同"使用
    en["secondary_muscles_cn"] = get_secondary_muscles_cn(
        exercise.get("secondary_muscles", [])
    )
    return en


if __name__ == "__main__":
    # 自检：打印字典规模与若干样例
    print("器械映射数：", len(EQUIPMENT_MAP))
    print("部位映射数：", len(BODY_PART_MAP))
    print("精选动作映射数：", len(NAME_MAP))
    print("分词翻译表词条数：", len(WORD_MAP))

    samples = ["dumbbell biceps curl", "3/4 sit-up", "seated cable row",
               "v-up", "close-grip bench press", "unknown weird move"]
    print("\n分词翻译样例：")
    for s in samples:
        print(f"  {s:30s} -> {translate_name(s)}")
