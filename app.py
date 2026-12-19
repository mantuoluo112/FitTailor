# -*- coding: utf-8 -*-
"""
Fit-Tailor：宿舍场景化健身助手 —— Streamlit 主界面（产品级精细化重构版）
================================================================

本版按产品级 UI 规范深度重构：
    一、全局布局与顶部视觉
        - CSS 修改 .block-container 为全宽布局，两侧不留大片空白。
        - 主界面 Banner：深色渐变 + 橙色细边框，三行排版（品牌小字 / 大标题 / 说明）。
        - 侧边栏顶部：极简 FT Logo + 标题 + 副标题。
        - 三 Tab：动作库 / 今日计划 / 项目说明，Tab 文本加大加粗。
    二、动作库卡片精细化
        - 一列 3 个，st.image 充满卡片宽度。
        - 严格文本层级：器械·部位 / 中文名 / 英文原名 / 主练·协同 / 📖动作指导。
    三、分页极简
        - 仅「上一页 / 下一页」，中间显示「第 X / Y 页」。
        - page_num 存 session_state，筛选变化时重置为 1，点击卡片不丢失。

设计原则：除用户明确要求展示的英文原名外，界面数据均为中文。
"""

import os
import re
import math
import json
import random

import streamlit as st

import dictionary as d


# ===========================================================================
# 页面配置：必须在脚本中最早调用，且只能调用一次
# ===========================================================================
st.set_page_config(
    page_title="Fit-Tailor：宿舍场景化健身助手",
    layout="wide",
    page_icon="💪",
)

# ---------------------------------------------------------------------------
# 反向查找字典：中文 → 英文 key
# ---------------------------------------------------------------------------
# dictionary.py 提供「英文 → 中文」正向映射；这里翻转得到「中文 → 英文」
# 反向映射，把界面选中的中文选项还原成过滤所需的英文 key。
EQUIPMENT_CN_TO_EN = {cn: en for en, cn in d.EQUIPMENT_MAP.items()}
BODY_PART_CN_TO_EN = {cn: en for en, cn in d.BODY_PART_MAP.items()}

ALL_OPTION = "全部"      # 下拉菜单「不限制」选项
PAGE_SIZE = 9            # 每页展示动作数（3 行 × 3 列）


# ===========================================================================
# CSS 注入：全宽布局、Tab 字号、卡片样式、隐藏菜单/水印
# ===========================================================================
def inject_css() -> None:
    """注入产品级 CSS：全宽布局、Tab 醒目、卡片立体感，并隐藏默认菜单与水印。"""
    css = """
    <style>
        /* 隐藏 Streamlit 默认右上角菜单与底部水印 */
        #MainMenu {visibility: hidden;}
        footer {visibility: hidden;}

        /* 全宽布局：取消中间容器 max-width 限制，两侧不留大片空白 */
        .block-container {
            padding-left: 2rem !important;
            padding-right: 2rem !important;
            max-width: 100% !important;
        }

        /* Tab 文本调大加粗，使切换栏更醒目 */
        .stTabs [role="tab"],
        [data-baseweb="tab"] {
            font-size: 18px !important;
            font-weight: 700 !important;
        }

        /* 卡片容器：圆角、灰蓝背景、活力橙发光阴影、内边距，保证立体感 */
        [class*="st-key-fitbox"] {
            border-radius: 12px !important;
            background-color: #1F2937 !important;
            box-shadow: 0 4px 12px rgba(255, 107, 0, 0.12) !important;
            padding: 15px !important;
            margin-bottom: 20px !important;
            border: 1px solid rgba(255, 107, 0, 0.15) !important;
        }
    </style>
    """
    st.markdown(css, unsafe_allow_html=True)


# ===========================================================================
# 顶部视觉：侧边栏极简品牌区 + 主界面三行大气 Banner
# ===========================================================================
def render_sidebar_brand() -> None:
    """侧边栏顶部极简品牌区：橙色圆角方块 FT Logo + 标题 + 副标题。"""
    st.markdown(
        '<div style="display:flex;align-items:center;gap:12px;padding:8px 0;">'
        # 左侧橙色圆角方块，白字 FT
        '<div style="width:44px;height:44px;border-radius:10px;flex-shrink:0;'
        'background:linear-gradient(135deg,#FF6B00,#FF8C42);'
        'display:flex;align-items:center;justify-content:center;'
        'font-weight:800;font-size:1.1em;color:#FFFFFF;'
        'box-shadow:0 3px 8px rgba(255,107,0,0.35);">FT</div>'
        # 右侧标题与副标题
        '<div>'
        '<div style="font-size:1.15em;font-weight:700;color:#E0E0E0;letter-spacing:1px;">'
        'FIT-TAILOR</div>'
        '<div style="font-size:0.78em;color:#9CA3AF;margin-top:2px;">宿舍健身裁剪师</div>'
        '</div>'
        '</div>',
        unsafe_allow_html=True,
    )


def render_main_banner() -> None:
    """
    主界面顶部三行大气 Banner。

    背景为深色渐变（#1E1E24 → #2D2D35），橙色细边框，圆角，内边距 30px。
    第一行：橙色小字 FIT-TAILOR；
    第二行：48px 白色大标题「把健身房，裁进宿舍。」；
    第三行：浅灰说明文字。
    """
    st.markdown(
        '<div style="background:linear-gradient(135deg,#1E1E24 0%,#2D2D35 100%);'
        'border:1px solid #FF6B00;border-radius:12px;padding:30px;'
        'box-shadow:0 8px 24px rgba(0,0,0,0.45);">'
        # 第一行：品牌小字
        '<div style="color:#FF6B00;font-weight:700;font-size:0.95em;letter-spacing:2px;">'
        'FIT-TAILOR</div>'
        # 第二行：大标题
        '<div style="color:#FFFFFF;font-weight:800;font-size:48px;'
        'margin-top:12px;line-height:1.2;">把健身房，裁进宿舍。</div>'
        # 第三行：说明
        '<div style="color:#9CA3AF;font-size:1em;margin-top:10px;">'
        '精准匹配宿舍场景下的训练动作，让每一寸空间都物尽其用</div>'
        '</div>',
        unsafe_allow_html=True,
    )


# ===========================================================================
# 数据缓存加载：读取 JSON 并全量汉化
# ===========================================================================
@st.cache_data(show_spinner=False)
def load_localized_data(data_path: str) -> list:
    """加载锻炼动作数据并全量汉化，结果缓存，避免每次刷新重新读取。"""
    with open(data_path, "r", encoding="utf-8") as f:
        raw_data = json.load(f)
    return [d.localize_exercise(ex) for ex in raw_data]


# ===========================================================================
# GIF 渲染：统一 HTML 白色画框容器（卡片与详情弹窗共用，不再混用 st.image）
# ===========================================================================
# 原数据集的 GitHub 原始文件托管前缀（images/ 与 videos/ 均托管于此）
GITHUB_RAW_BASE = "https://raw.githubusercontent.com/hasaneyldrm/exercises-dataset/main/"


def format_url(path: str) -> str:
    """
    将本地相对路径转换为 GitHub 原始文件 URL，供 Streamlit Cloud 部署使用。

    - 相对路径（如 videos/xxx.gif）：拼接 GitHub raw 前缀，返回完整 URL；
    - 已是 HTTP/HTTPS 开头：原样直接返回。

    不修改原始 JSON 文件，仅在渲染时动态转换路径。
    """
    if not path:
        return ""
    if path.lower().startswith(("http://", "https://")):
        return path
    return GITHUB_RAW_BASE + path.lstrip("/")


def render_gif_box(ex: dict, zoom: bool = False) -> None:
    """
    统一动图渲染：白色圆角画框容器内居中展示网络 GIF（卡片与详情弹窗共用）。

    所有动图统一使用 HTML 渲染，不再混用 st.image：
      - 外层 div：固定 220px 高白底圆角框，flex 居中，透明背景 GIF 显示在白框内，
        避免出现深色背景；
      - 内层 img：object-fit:contain 等比缩放居中，保留动画、不转 base64、不裁剪四肢；
      - 加载失败时优雅降级为提示文案，不致整页异常；
      - zoom=True 时对原始画布留白过大的少数动作做轻微缩放（scale(1.1)），无法自动
        判断时保持默认居中，优先保证所有卡片容器尺寸一致。

    Args:
        ex: 单条动作记录（dict），需含 gif_url 与 name_cn 字段。
        zoom: 是否对留白过大的 GIF 做轻微放大，默认 False（保持居中，保证一致）。
    """
    gif_url = format_url(ex.get("gif_url", ""))
    if not gif_url:
        st.caption("（动图暂缺）")
        return

    # 留白过大的 GIF 轻微放大；无法自动判断时保持 object-fit:contain 居中
    scale_style = "transform:scale(1.1);transform-origin:center;" if zoom else ""
    img_style = (
        f"max-width:100%;max-height:100%;width:auto;height:auto;"
        f"object-fit:contain;{scale_style}"
    )
    html = (
        '<div style="width:100%;height:220px;background:#ffffff;'
        'border-radius:10px;display:flex;align-items:center;'
        'justify-content:center;overflow:hidden;">'
        f'<img src="{gif_url}" style="{img_style}" '
        f'alt="{ex["name_cn"]}" loading="lazy" '
        "onerror=\"this.style.display='none';"
        "this.nextElementSibling.style.display='flex'\">"
        '<div style="display:none;color:#9CA3AF;font-size:0.85em;">'
        '动图加载失败，请检查网络</div>'
        '</div>'
    )
    st.markdown(html, unsafe_allow_html=True)


# ===========================================================================
# 收藏状态管理
# ===========================================================================
def _toggle_fav(fid: str) -> None:
    """切换指定动作的收藏状态（供按钮 on_click 回调使用）。"""
    if fid in st.session_state["favorites"]:
        st.session_state["favorites"].discard(fid)
    else:
        st.session_state["favorites"].add(fid)


def _fav_label(ex: dict) -> str:
    """根据收藏状态返回按钮文案。"""
    return "⭐ 已收藏" if ex["id"] in st.session_state["favorites"] else "☆ 收藏"


# ===========================================================================
# 动作详情：弹窗渲染 + 版本兼容封装
# ===========================================================================
def _render_detail(ex: dict) -> None:
    """在弹窗内部渲染动作详情：GIF 动图、步骤、收藏按钮。"""
    st.subheader(ex["name_cn"])
    st.markdown(
        f"**目标肌肉**：{ex['target_cn']}　**主要肌群**：{ex['muscle_group_cn']}"
    )
    st.markdown(f"🏷️ 器械：{ex['equipment_cn']}　|　部位：{ex['body_part_cn']}")

    # GIF：网络 URL 渲染，等比充满宽度，保证动图可播
    render_gif_box(ex)

    steps = (ex.get("instruction_steps") or {}).get("zh", [])
    if steps:
        st.markdown("\n".join([f"- {step}" for step in steps]))
    else:
        st.caption("暂无指导步骤")

    st.button(
        _fav_label(ex),
        key=f"favdlg_{ex['id']}",
        on_click=_toggle_fav,
        args=[ex["id"]],
    )


# 按版本兼容性条件定义 show_detail：装饰器形式（推荐）或内联兜底
# 注意：Streamlit 的 st.dialog 在 1.68 版本仅支持「装饰器」用法（@st.dialog），
# 不支持 with 上下文管理器。因此根据是否支持 st.dialog 决定定义方式。
if hasattr(st, "dialog"):

    @st.dialog("动作详情", dismissible=True)
    def show_detail(ex: dict) -> None:
        """弹窗版本：调用即弹出动作详情模态框，展示 GIF、步骤与收藏。"""
        _render_detail(ex)

else:

    def show_detail(ex: dict) -> None:
        """兼容兜底：无 st.dialog 时内联展示详情。"""
        st.subheader("动作详情")
        _render_detail(ex)


# ===========================================================================
# 卡片文本层级排版（统一固定最小高度 + 行数裁剪，保证三列高度对齐）
# ===========================================================================
def render_card_text(ex: dict) -> None:
    """
    卡片文本区统一排版（居左对齐），固定最小高度 + 行数裁剪，超出省略。

    文本层级：
      - 顶部信息行：器械 · 部位（固定最小高度，单行）；
      - 中文标题：最多 2 行，超出省略；
      - 英文副标题：最多 1 行，超出省略；
      - 肌肉行：主练 | 协同，最多 2 行，超出省略。

    通过固定最小高度与 line-clamp 约束，保证不同卡片文本区高度一致、不发生漂移。
    """
    # 第一行：器械 · 部位（固定最小高度，单行）
    st.markdown(
        f'<div style="color:#9CA3AF;font-size:0.82em;'
        f'min-height:1.4em;line-height:1.4;">'
        f'{ex["equipment_cn"]} · {ex["body_part_cn"]}</div>',
        unsafe_allow_html=True,
    )
    # 第二行：中文动作名（最多 2 行，超出省略）
    st.markdown(
        f'<div style="color:#F9FAFB;font-size:1.2em;font-weight:700;'
        f'margin:3px 0;line-height:1.3;min-height:2.6em;'
        f'display:-webkit-box;-webkit-box-orient:vertical;'
        f'-webkit-line-clamp:2;overflow:hidden;">{ex["name_cn"]}</div>',
        unsafe_allow_html=True,
    )
    # 第三行：英文原名（最多 1 行，超出省略）
    st.markdown(
        f'<div style="color:#6B7280;font-size:0.72em;font-style:italic;'
        f'line-height:1.4;min-height:1.4em;'
        f'display:-webkit-box;-webkit-box-orient:vertical;'
        f'-webkit-line-clamp:1;overflow:hidden;">'
        f'{ex["name"].lower()}</div>',
        unsafe_allow_html=True,
    )
    # 第四行：主练 | 协同（最多 2 行，超出省略）
    syn = ex.get("secondary_muscles_cn", "")
    syn_part = f" | 协同: {syn}" if syn else ""
    st.markdown(
        f'<div style="color:#D1D5DB;font-size:0.82em;margin-top:4px;'
        f'line-height:1.4;min-height:1.4em;'
        f'display:-webkit-box;-webkit-box-orient:vertical;'
        f'-webkit-line-clamp:2;overflow:hidden;">'
        f'主练: {ex["target_cn"]}{syn_part}</div>',
        unsafe_allow_html=True,
    )


# ===========================================================================
# 动作卡片渲染（三列布局，统一卡片格式：文本区/GIF/展开器/按钮行对齐一致）
# ===========================================================================
def render_card(col, ex: dict) -> None:
    """
    在给定列容器中渲染单个动作卡片（统一卡片格式）。

    结构：文本区（固定高度/行数裁剪）→ 统一 GIF 画框 → 📖动作指导（固定于底部）
          → 收藏/详情按钮行（等宽对齐、间距一致，避免某列漂移）。
    """
    # key 前缀 fitbox_ 用于 CSS 选中卡片样式；key 含 id 保证唯一
    with col.container(border=True, key=f"fitbox_card_{ex['id']}"):
        # 文本区：统一高度与行数裁剪
        render_card_text(ex)

        # GIF：统一白色画框容器渲染，固定高度、等比缩放居中，所有卡片视觉一致
        render_gif_box(ex)

        # 动作指导：折叠展示中文步骤，固定在卡片底部区域
        steps = (ex.get("instruction_steps") or {}).get("zh", [])
        with st.expander("📖 动作指导"):
            if steps:
                st.markdown("\n".join([f"- {step}" for step in steps]))
            else:
                st.caption("暂无指导步骤")

        # 收藏 / 详情 按钮行：等宽对齐、间距一致，避免某列漂移
        st.markdown('<div style="height:8px;"></div>', unsafe_allow_html=True)
        btn_c1, btn_c2 = col.columns(2, gap="small")
        with btn_c1:
            st.button(
                _fav_label(ex),
                key=f"fav_{ex['id']}",
                on_click=_toggle_fav,
                args=[ex["id"]],
                width="stretch",
            )
        with btn_c2:
            if st.button("详情", key=f"detail_{ex['id']}", width="stretch"):
                show_detail(ex)


# ===========================================================================
# 分页器：极简「上一页 / 下一页」
# ===========================================================================
def render_paginator(total_pages: int, current: int) -> None:
    """
    渲染极简分页器：左「上一页」、中「第 X / Y 页」、右「下一页」。

    page_num 存于 session_state，点击按钮更新后自动触发重渲染刷新动作列表。
    """
    if total_pages <= 1:
        return

    left, mid, right = st.columns([1, 4, 1])
    with left:
        if st.button("⬅️ 上一页", key="page_prev", width="stretch"):
            if st.session_state["page_num"] > 1:
                st.session_state["page_num"] -= 1
    with mid:
        st.markdown(
            f'<div style="text-align:center;color:#9CA3AF;'
            f'padding:10px 0;font-size:0.95em;">第 {current} / {total_pages} 页</div>',
            unsafe_allow_html=True,
        )
    with right:
        if st.button("下一页 ➡️", key="page_next", width="stretch"):
            if st.session_state["page_num"] < total_pages:
                st.session_state["page_num"] += 1


# ===========================================================================
# 今日训练计划：固定三阶段（热身 → 正式训练 → 放松拉伸）
# ===========================================================================
# 热身动态激活词 / 放松静态拉伸词
WARMUP_DYNAMIC_WORDS = (
    "circle", "mobility", "warm", "step", "twist",
    "swing", "rotation", "bend", "jump",
)
COOLDOWN_STRETCH_WORDS = (
    "stretch", "relax", "yoga", "roll", "hang", "lateral bend",
)
# 热身/放松回退时的兜底部位
FALLBACK_PARTS = ("waist", "upper legs", "back", "chest")


def _is_bodyweight(ex: dict) -> bool:
    """是否为徒手/无器械动作（热身、放松仅使用徒手动作）。"""
    return ex.get("equipment") == "body weight"


def _has_keyword(ex: dict, words) -> bool:
    """动作英文名是否包含任一关键词。"""
    name = (ex.get("name") or "").lower()
    return any(w in name for w in words)


def _phase_pools(all_data: list, body_part_key: str, words, excluded_ids: set) -> list:
    """
    构建热身/放松的四级回退候选池（按优先级，均为徒手动作）。

    Level 1：当前部位 + 徒手 + 关键词；
    Level 2：当前部位 + 徒手（轻量，不限词）；
    Level 3：waist/upper legs/back/chest + 徒手 + 关键词；
    Level 4：全库徒手 + 关键词（活动度/拉伸）。
    """
    seen = set(excluded_ids)

    def in_current_part(ex):
        # 选「全部」时不限部位
        return body_part_key is None or ex.get("body_part") == body_part_key

    lvl1 = [
        ex for ex in all_data
        if _is_bodyweight(ex) and in_current_part(ex)
        and _has_keyword(ex, words) and ex["id"] not in seen
    ]
    lvl2 = [
        ex for ex in all_data
        if _is_bodyweight(ex) and in_current_part(ex) and ex["id"] not in seen
    ]
    lvl3 = [
        ex for ex in all_data
        if _is_bodyweight(ex) and ex.get("body_part") in FALLBACK_PARTS
        and _has_keyword(ex, words) and ex["id"] not in seen
    ]
    lvl4 = [
        ex for ex in all_data
        if _is_bodyweight(ex) and _has_keyword(ex, words) and ex["id"] not in seen
    ]
    return [lvl1, lvl2, lvl3, lvl4]


def _pick_phase(all_data: list, body_part_key: str, words, need: int,
                excluded_ids: set) -> list:
    """按四级回退优先级凑够 need 个动作，按 id 去重，仅返回徒手动作。"""
    picked = []
    seen = set(excluded_ids)
    for lvl in _phase_pools(all_data, body_part_key, words, seen):
        if len(picked) >= need:
            break
        candidates = [ex for ex in lvl if ex["id"] not in seen]
        random.shuffle(candidates)
        take = min(need - len(picked), len(candidates))
        for ex in candidates[:take]:
            picked.append(ex)
            seen.add(ex["id"])
    return picked


def _pick_formal(plan_pool: list, need: int = 4, min_need: int = 3):
    """
    从当前筛选结果中选 3—4 个正式训练动作，优先不同 name_cn。

    - 候选池不足 3 个：返回全部候选（不混入其他器械），并返回提示标记；
    - 优先选取 name_cn 互不相同的动作；
    - 去重后仍不足时补入同名动作（计划渲染时用英文名/部位区分展示）。

    Returns:
        (动作列表, 是否动作较少需提示)
    """
    candidates = list(plan_pool)
    if len(candidates) < min_need:
        return list(candidates), True

    # 优先不同 name_cn
    seen_names = set()
    unique = []
    for ex in candidates:
        name_cn = ex.get("name_cn", "")
        if name_cn not in seen_names:
            seen_names.add(name_cn)
            unique.append(ex)

    if len(unique) >= min_need:
        random.shuffle(unique)
        return unique[:min(need, len(unique))], False

    # 去重后不足，补入同名动作（保持去重 id）
    result = list(unique)
    seen_ids = {ex["id"] for ex in result}
    for ex in candidates:
        if len(result) >= need:
            break
        if ex["id"] not in seen_ids:
            result.append(ex)
            seen_ids.add(ex["id"])
    return result, False


def build_plan(plan_pool: list, all_data: list, body_part_key: str) -> dict:
    """
    生成今日训练计划，固定三阶段：热身 → 正式训练 → 放松拉伸。

    Args:
        plan_pool: 当前筛选结果（已按器械+部位过滤），仅用于正式训练。
        all_data: 全量本地化动作数据，供热身/放松回退选取徒手动作。
        body_part_key: 当前选中的身体部位英文 key（选「全部」时为 None）。

    Returns:
        含 warmup / formal / cooldown / formal_warning 的字典。三阶段始终
        存在（即使某阶段为空列表），渲染时三标题均会显示。
    """
    selected = set()

    # 1. 正式训练：严格从当前筛选结果选取，优先不同 name_cn
    formal, formal_short = _pick_formal(plan_pool)
    for ex in formal:
        selected.add(ex["id"])

    # 2. 热身（2 个）：仅徒手，四级回退，排除已选，不出现当前器械
    warmup = _pick_phase(all_data, body_part_key, WARMUP_DYNAMIC_WORDS, 2, selected)
    for ex in warmup:
        selected.add(ex["id"])

    # 3. 放松拉伸（2 个）：仅徒手，四级回退，排除已选，尽量不与热身重复
    cooldown = _pick_phase(all_data, body_part_key, COOLDOWN_STRETCH_WORDS, 2, selected)

    return {
        "warmup": warmup,
        "formal": formal,
        "cooldown": cooldown,
        "formal_warning": "当前筛选下正式训练动作较少" if formal_short else None,
    }


def render_plan(plan: dict) -> None:
    """
    固定渲染三阶段：热身 → 正式训练 → 放松拉伸，三标题始终显示，不整段消失。

    热身/放松代号 R，正式为 01/02/03；正式训练中 name_cn 重复的动作，
    渲染时补充英文名做区分。
    """
    sections = [
        ("热身", plan.get("warmup", []), "R", "2组 × 10次", False),
        ("正式训练", plan.get("formal", []), "序号", "3组 × 12次", True),
        ("放松拉伸", plan.get("cooldown", []), "R", "2组 × 15次", False),
    ]

    # 正式训练中 name_cn 重复的，展示时补充英文名区分
    formal = plan.get("formal", [])
    dup_names = {
        name_cn for name_cn in (ex.get("name_cn", "") for ex in formal)
        if sum(1 for e in formal if e.get("name_cn") == name_cn) > 1
    }

    for title, actions, label_mode, sets, is_formal in sections:
        # 三阶段标题始终显示
        st.markdown(
            f'<div style="color:#FF6B00;font-weight:700;'
            f'padding:8px 2px 4px;margin-top:8px;">{title}</div>',
            unsafe_allow_html=True,
        )
        # 正式训练动作较少提示
        if is_formal and plan.get("formal_warning"):
            st.warning(plan["formal_warning"])
        if not actions:
            st.caption("暂无推荐动作")
            continue
        for i, ex in enumerate(actions, 1):
            label = f"0{i}" if label_mode == "序号" else "R"
            c_main, c_btn = st.columns([5, 1], gap="small")
            with c_main:
                ex_name = ex["name_cn"]
                if is_formal and ex_name in dup_names:
                    ex_name = f"{ex_name}（{ex['name'].lower()}）"
                st.markdown(
                    f'<div style="display:flex;justify-content:space-between;'
                    f'align-items:center;padding:8px 4px;'
                    f'border-bottom:1px solid #333;">'
                    f'<div><b style="color:#FF6B00;">{label}</b> &nbsp; '
                    f'{ex_name} · {ex["body_part_cn"]}</div>'
                    f'<div style="color:#9CA3AF;">💡 {sets}</div>'
                    f'</div>',
                    unsafe_allow_html=True,
                )
            with c_btn:
                if st.button("▶️ 开始", key=f"start_{ex['id']}", width="content"):
                    show_detail(ex)


def render_about() -> None:
    """Tab 3：项目说明，介绍产品定位、功能与使用方式。"""
    st.markdown(
        '<div style="background:#1F2937;border-radius:12px;padding:20px 24px;'
        'border:1px solid rgba(255,107,0,0.15);">'
        '<div style="color:#FF6B00;font-weight:700;font-size:1.2em;margin-bottom:12px;">'
        '📖 关于 Fit-Tailor</div>'
        '<div style="color:#D1D5DB;line-height:1.8;">'
        '<b>产品定位</b><br>'
        'Fit-Tailor（宿舍健身裁剪师）是一款面向大学生宿舍场景的健身动作匹配系统，'
        '将专业健身房动作「裁剪」进有限的宿舍空间，让训练不再受场地与器械限制。'
        '<br><br>'
        '<b>核心功能</b><br>'
        '• <b>动作库</b>：1300+ 动作，支持按器械、部位筛选与关键词搜索，三列卡片浏览。<br>'
        '• <b>今日计划</b>：依据所选器械与部位，智能生成热身、正式训练、放松三段计划，'
        '一键重新生成不同方案，点击「开始」即可查看动作详情边看边练。<br>'
        '• <b>动作详情</b>：弹窗展示动图、目标肌肉与中文指导步骤，支持收藏。<br>'
        '• <b>全汉化</b>：界面与数据展示均为中文，动作名称专业翻译。'
        '<br><br>'
        '<b>使用方式</b><br>'
        '在左侧选择器械与部位，或在动作库顶部搜索；翻页浏览动作；'
        '进入「今日计划」一键生成训练方案，按时间轴依次完成。'
        '</div></div>',
        unsafe_allow_html=True,
    )


# ===========================================================================
# 主程序
# ===========================================================================
def main() -> None:
    # ---- 注入产品级 CSS ----
    inject_css()

    # ---- 初始化 session_state（必须在最开始，保证 page_num 等状态存在）----
    if "page_num" not in st.session_state:
        st.session_state["page_num"] = 1
    if "_last_sig" not in st.session_state:
        st.session_state["_last_sig"] = None
    if "favorites" not in st.session_state:
        st.session_state["favorites"] = set()
    if "today_plan" not in st.session_state:
        st.session_state["today_plan"] = None

    # ---- 数据加载（缓存命中后开销极小）----
    base_dir = os.path.dirname(os.path.abspath(__file__))
    data_path = os.path.join(base_dir, "data", "exercises.json")
    data = load_localized_data(data_path)
    by_id = {ex["id"]: ex for ex in data}

    # ---- 侧边栏：品牌区 + 筛选器 + 收藏列表 ----
    with st.sidebar:
        render_sidebar_brand()
        st.header("筛选条件")
        equipment_options = [ALL_OPTION] + list(d.EQUIPMENT_MAP.values())
        body_part_options = [ALL_OPTION] + list(d.BODY_PART_MAP.values())
        selected_eq_cn = st.selectbox("选择可用器械", equipment_options)
        selected_bp_cn = st.selectbox("目标锻炼部位", body_part_options)

        # 反向查找：中文选项 → 英文 key（选「全部」则为 None，跳过该条件）
        selected_eq_key = (
            None if selected_eq_cn == ALL_OPTION else EQUIPMENT_CN_TO_EN[selected_eq_cn]
        )
        selected_bp_key = (
            None if selected_bp_cn == ALL_OPTION else BODY_PART_CN_TO_EN[selected_bp_cn]
        )

        # 收藏列表：点击具体动作名字直接触发详情弹窗
        st.divider()
        st.subheader("⭐ 我的收藏")
        favs = st.session_state["favorites"]
        if not favs:
            st.caption("暂无收藏，点击卡片按钮收藏动作。")
        else:
            st.caption(f"已收藏 {len(favs)} 个，点击名字查看详情：")
            for fid in favs:
                ex = by_id.get(fid)
                if ex and st.button(ex["name_cn"], key=f"favclick_{fid}"):
                    show_detail(ex)

    # ---- 主界面顶部三行大气 Banner ----
    render_main_banner()

    # ---- 三 Tab ----
    tab1, tab2, tab3 = st.tabs(["🏋️ 动作库", "📅 今日计划", "📖 项目说明"])

    # ============== Tab 1：动作库 ==============
    with tab1:
        st.subheader("动作库")
        search = st.text_input(
            "🔍 搜索动作名称",
            placeholder="输入中文或英文关键词，如：哑铃、深蹲、curl",
        )

        # 核心过滤：器械 + 部位双重匹配 —— 即 plan_pool，严格等于当前筛选结果
        plan_pool = [
            ex for ex in data
            if (selected_eq_key is None or ex["equipment"] == selected_eq_key)
            and (selected_bp_key is None or ex["body_part"] == selected_bp_key)
        ]
        # 存入 session_state，供「今日计划」使用（计划不受搜索框影响，只看侧边栏筛选）
        st.session_state["_plan_pool"] = plan_pool

        # 搜索过滤：仅用于动作库展示，基于 plan_pool 进一步收窄
        filtered = list(plan_pool)
        q = search.strip().lower()
        if q:
            filtered = [
                ex for ex in filtered
                if q in ex.get("name_cn", "").lower()
                or q in ex.get("name", "").lower()
            ]

        # 筛选条件变化时强制重置到第 1 页
        sig = (selected_eq_key, selected_bp_key, q)
        if st.session_state["_last_sig"] != sig:
            st.session_state["page_num"] = 1
            st.session_state["_last_sig"] = sig

        # 分页展示
        if not filtered:
            st.warning("没有找到符合当前条件的动作，请尝试更换器械或部位哦~ 🏋️‍♂️")
        else:
            total_pages = math.ceil(len(filtered) / PAGE_SIZE)
            # 页码越界保护（过滤结果变少时钳制）
            page_num = min(st.session_state["page_num"], total_pages)
            st.session_state["page_num"] = page_num

            start = (page_num - 1) * PAGE_SIZE
            current_batch = filtered[start:start + PAGE_SIZE]
            st.success(f"第 {page_num}/{total_pages} 页 · 共 {len(filtered)} 个动作")

            # 嵌套列：3 行 × 3 列，每页 9 个
            for _ in range(3):
                row_cols = st.columns(3)
                for col in row_cols:
                    if current_batch:
                        render_card(col, current_batch.pop(0))

            # 极简分页器：上一页 / 第X页 / 下一页
            render_paginator(total_pages, page_num)

    # ============== Tab 2：今日计划 ==============
    with tab2:
        st.subheader("今日训练计划")
        if st.button("✨ 一键生成今日训练计划", type="primary", key="gen_plan"):
            # 正式训练严格使用当前筛选结果 plan_pool；热身/放松从全库徒手动作回退选取
            plan_pool = st.session_state.get("_plan_pool", [])
            st.session_state["today_plan"] = build_plan(plan_pool, data, selected_bp_key)

        plan = st.session_state["today_plan"]
        if plan:
            render_plan(plan)
            # 底部重新生成：在当前合法候选池内重新采样，保持三阶段完整与去重
            def _regen_plan() -> None:
                pool = st.session_state.get("_plan_pool", [])
                st.session_state["today_plan"] = build_plan(pool, data, selected_bp_key)

            # 按钮上方注入留白，避免与上方「放松拉伸」列表过于拥挤
            st.markdown('<div style="margin-top:30px;"></div>', unsafe_allow_html=True)
            st.button("🔄 重新生成推荐方案", key="regen_plan",
                      on_click=_regen_plan, type="primary")
        else:
            st.info("选择左侧器械与部位后，点击上方按钮生成今日训练计划。")

    # ============== Tab 3：项目说明 ==============
    with tab3:
        render_about()


main()
