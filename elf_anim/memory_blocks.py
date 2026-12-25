import math
from typing import Optional, Sequence

from manim import (
    DOWN,
    LEFT,
    RIGHT,
    UP,
    Arrow,
    DashedLine,
    DoubleArrow,
    Line,
    Polygon,
    Rectangle,
    RoundedRectangle,
    Text,
    VGroup,
    VMobject,
)

from .theme import (
    COL_BSS,
    COL_DIM_RED,
    FONT_MAIN,
    FONT_SANS,
    TAPE_BG,
    TEXT_DIM,
    TEXT_MUTED,
    WHITE,
    ZERO_BG,
    ZERO_COLOR,
)


def make_zero_grid(
    x_left: float,
    y_top: float,
    width: float,
    height: float,
    zero_color: str = ZERO_COLOR,
    bg_color: str = ZERO_BG,
    border_color: Optional[str] = None,
    overlay_label: Optional[str] = None,
) -> VGroup:
    bg = Rectangle(
        width=width,
        height=height,
        fill_color=bg_color,
        fill_opacity=0.95,
        stroke_color=border_color if border_color else WHITE,
        stroke_width=1.6 if border_color else 0.7,
        stroke_opacity=0.95 if border_color else 0.35,
    )
    bg.move_to([x_left + width / 2, y_top - height / 2, 0.0])

    # подбираем число строк нулей так, чтобы они равномерно заполняли блок без нахлеста
    row_step = 0.175
    n_rows = max(1, int((height - 0.06) / row_step))
    cols_text = "0 0 0 0 0 0 0 0 0 0 0 0"

    rows = VGroup()
    for _ in range(n_rows):
        row = Text(cols_text, font=FONT_MAIN, font_size=10, color=zero_color)
        if row.width > width - 0.24:
            row.scale_to_fit_width(width - 0.24)
        rows.add(row)

    rows.arrange(DOWN, buff=0.055)
    if rows.height > height - 0.08:
        rows.scale_to_fit_height(height - 0.08)
    rows.move_to(bg.get_center())

    group = VGroup(bg, rows)

    if overlay_label:
        pill = RoundedRectangle(
            width=min(width - 0.35, 2.25),
            height=0.34,
            corner_radius=0.06,
            fill_color=bg_color,
            fill_opacity=0.92,
            stroke_color=border_color if border_color else COL_BSS,
            stroke_width=1.6,
        )
        pill.move_to(bg.get_center())
        lbl = Text(overlay_label, font=FONT_MAIN, font_size=14, weight="BOLD", color=WHITE)
        if lbl.width > pill.width - 0.16:
            lbl.scale_to_fit_width(pill.width - 0.16)
        lbl.move_to(pill.get_center())
        group.add(pill, lbl)

    return group


def make_section_block(
    x_left: float,
    y_top: float,
    width: float,
    height: float,
    color: str,
    label: str,
    text_color: str = WHITE,
    font_size: int = 17,
    fill_opacity: float = 0.92,
) -> VGroup:
    rect = Rectangle(
        width=width,
        height=height,
        fill_color=color,
        fill_opacity=fill_opacity,
        stroke_color=WHITE,
        stroke_width=1.4,
    )
    rect.move_to([x_left + width / 2, y_top - height / 2, 0.0])

    txt = Text(label, font=FONT_MAIN, font_size=font_size, weight="BOLD", color=text_color)
    if txt.width > width - 0.24:
        txt.scale_to_fit_width(width - 0.24)
    if txt.height > height - 0.06:
        txt.scale_to_fit_height(height - 0.06)
    txt.move_to(rect.get_center())
    return VGroup(rect, txt)


def make_wavy_top(x_left: float, width: float, y_base: float, amplitude: float = 0.12) -> VMobject:
    # волнистая верхняя граница ленты показывает, что адресное пространство продолжается выше
    wave = VMobject(stroke_color=WHITE, stroke_width=2.2)
    points = []
    steps = 48
    for i in range(steps + 1):
        t = i / steps
        x = x_left + width * t
        y = y_base + 0.18 + amplitude * math.sin(t * 4.0 * math.pi)
        points.append([x, y, 0.0])
    wave.set_points_smoothly(points)

    left_leg = Line([x_left, y_base, 0.0], points[0], stroke_color=WHITE, stroke_width=2.2)
    right_leg = Line([x_left + width, y_base, 0.0], points[-1], stroke_color=WHITE, stroke_width=2.2)
    return VGroup(wave, left_leg, right_leg)


def make_address_ruler(
    x_left: float,
    x_right: float,
    y_pos: float,
    addr_text: str,
    side: str = "left",
    draw_inner_line: bool = True,
) -> VGroup:
    items = VGroup()
    if side == "left":
        tick = Line([x_left - 0.85, y_pos, 0.0], [x_left, y_pos, 0.0], stroke_color=WHITE, stroke_width=1.6)
        lbl = Text(addr_text, font=FONT_MAIN, font_size=12, color=WHITE)
        lbl.next_to(tick, UP, buff=0.04)
        lbl.align_to(tick, LEFT)
        items.add(tick, lbl)
    else:
        tick = Line([x_right, y_pos, 0.0], [x_right + 1.05, y_pos, 0.0], stroke_color=WHITE, stroke_width=1.6)
        lbl = Text(addr_text, font=FONT_MAIN, font_size=12, color=WHITE)
        lbl.next_to(tick, UP, buff=0.04)
        lbl.align_to(tick, RIGHT)
        items.add(tick, lbl)

    if draw_inner_line:
        inner = Line([x_left, y_pos, 0.0], [x_right, y_pos, 0.0], stroke_color=WHITE, stroke_width=1.6)
        items.add(inner)
    return items


def make_segment_bracket(
    x_left_edge: float,
    y_top: float,
    y_bot: float,
    color: str,
    seg_title: str,
    perms: str,
) -> VGroup:
    x_bar = x_left_edge + 0.22
    top_tick = Line([x_left_edge + 0.04, y_top - 0.03, 0.0], [x_bar, y_top - 0.03, 0.0], stroke_color=color, stroke_width=3.0)
    bot_tick = Line([x_left_edge + 0.04, y_bot + 0.03, 0.0], [x_bar, y_bot + 0.03, 0.0], stroke_color=color, stroke_width=3.0)
    v_bar = Line([x_bar, y_top - 0.03, 0.0], [x_bar, y_bot + 0.03, 0.0], stroke_color=color, stroke_width=3.0)

    title_txt = Text(seg_title, font=FONT_MAIN, font_size=14, weight="BOLD", color=color)
    perm_box = RoundedRectangle(
        width=0.72,
        height=0.30,
        corner_radius=0.05,
        fill_color=color,
        fill_opacity=0.22,
        stroke_color=color,
        stroke_width=1.6,
    )
    perm_txt = Text(perms, font=FONT_MAIN, font_size=13, weight="BOLD", color=WHITE)
    perm_txt.move_to(perm_box.get_center())
    perm_pill = VGroup(perm_box, perm_txt)

    label_stack = VGroup(title_txt, perm_pill).arrange(DOWN, aligned_edge=LEFT, buff=0.06)
    label_stack.move_to([x_bar + 0.16 + label_stack.width / 2, (y_top + y_bot) / 2, 0.0])

    return VGroup(top_tick, bot_tick, v_bar, label_stack)


def make_mapping_ribbon(
    src_x: float,
    src_y_top: float,
    src_y_bot: float,
    dst_x: float,
    dst_y_top: float,
    dst_y_bot: float,
    color: str,
    opacity: float = 0.46,
) -> Polygon:
    # полупрозрачная трапеция наглядно связывает диапазон байтов на диске и в виртуальной памяти
    poly = Polygon(
        [src_x, src_y_top, 0.0],
        [dst_x, dst_y_top, 0.0],
        [dst_x, dst_y_bot, 0.0],
        [src_x, src_y_bot, 0.0],
        fill_color=color,
        fill_opacity=opacity,
        stroke_color=color,
        stroke_width=1.2,
        stroke_opacity=0.75,
    )
    return poly


def make_page_permission_tag(
    x_left: float,
    y_center: float,
    seg_name: str,
    perms: str,
    color: str,
) -> VGroup:
    box = RoundedRectangle(
        width=1.32,
        height=0.66,
        corner_radius=0.06,
        fill_color=TAPE_BG,
        fill_opacity=0.92,
        stroke_color=color,
        stroke_width=1.8,
    )
    box.move_to([x_left + box.width / 2, y_center, 0.0])

    t_seg = Text(seg_name, font=FONT_MAIN, font_size=12, weight="BOLD", color=color)
    t_prm = Text(f"[{perms}]", font=FONT_MAIN, font_size=13, weight="BOLD", color=WHITE)
    stack = VGroup(t_seg, t_prm).arrange(DOWN, buff=0.05)
    stack.move_to(box.get_center())
    return VGroup(box, stack)


def make_dimension_bracket(
    x_edge: float,
    y_top: float,
    y_bot: float,
    label_top: str,
    label_sub: str,
    side: str = "right",
) -> VGroup:
    # красная размерная стрелка для акцента на выравнивании страниц 0x1000 (4 КБ)
    if side == "right":
        x_arrow = x_edge + 1.72
        g_top = Line([x_edge, y_top, 0.0], [x_arrow + 0.18, y_top, 0.0], stroke_color=COL_DIM_RED, stroke_width=2.0)
        g_bot = Line([x_edge, y_bot, 0.0], [x_arrow + 0.18, y_bot, 0.0], stroke_color=COL_DIM_RED, stroke_width=2.0)
        arrow = DoubleArrow(
            [x_arrow, y_top, 0.0],
            [x_arrow, y_bot, 0.0],
            buff=0.0,
            stroke_color=COL_DIM_RED,
            stroke_width=2.4,
            tip_length=0.16,
        )
        t1 = Text(label_top, font=FONT_MAIN, font_size=15, weight="BOLD", color=COL_DIM_RED)
        t2 = Text(label_sub, font=FONT_SANS, font_size=12, color=COL_DIM_RED)
        lbl = VGroup(t1, t2).arrange(DOWN, buff=0.04)
        lbl.next_to(arrow, RIGHT, buff=0.10)
        return VGroup(g_top, g_bot, arrow, lbl)

    x_arrow = x_edge - 0.95
    g_top = Line([x_edge, y_top, 0.0], [x_arrow - 0.16, y_top, 0.0], stroke_color=COL_DIM_RED, stroke_width=2.0)
    g_bot = Line([x_edge, y_bot, 0.0], [x_arrow - 0.16, y_bot, 0.0], stroke_color=COL_DIM_RED, stroke_width=2.0)
    arrow = DoubleArrow(
        [x_arrow, y_top, 0.0],
        [x_arrow, y_bot, 0.0],
        buff=0.0,
        stroke_color=COL_DIM_RED,
        stroke_width=2.4,
        tip_length=0.16,
    )
    lbl = Text(label_top, font=FONT_MAIN, font_size=15, weight="BOLD", color=COL_DIM_RED)
    lbl.next_to(arrow, LEFT, buff=0.10)
    return VGroup(g_top, g_bot, arrow, lbl)


def make_bss_zero_line(x_left: float, width: float, y_pos: float) -> VGroup:
    line = DashedLine(
        [x_left, y_pos, 0.0],
        [x_left + width, y_pos, 0.0],
        dash_length=0.12,
        stroke_color=COL_BSS,
        stroke_width=3.4,
    )
    callout_arrow = Arrow(
        [x_left - 0.65, y_pos + 0.14, 0.0],
        [x_left - 0.04, y_pos, 0.0],
        buff=0.0,
        stroke_color=COL_BSS,
        stroke_width=2.0,
        max_tip_length_to_length_ratio=0.30,
    )
    txt = Text(".bss\n(0 байт)", font=FONT_MAIN, font_size=12, weight="BOLD", color=COL_BSS)
    txt.next_to(callout_arrow.get_start(), LEFT, buff=0.08)
    return VGroup(line, callout_arrow, txt)
