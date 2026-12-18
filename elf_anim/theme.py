from typing import Sequence

from manim import (
    DOWN,
    LEFT,
    RIGHT,
    UP,
    AnimationGroup,
    CubicBezier,
    Dot,
    FadeIn,
    FadeOut,
    Line,
    MoveAlongPath,
    Rectangle,
    Scene,
    SurroundingRectangle,
    Text,
    Transform,
    VGroup,
    rate_functions,
)

BG_DARK = "#141414"
BG_PANEL = "#1C1C1C"
BG_PANEL_ALT = "#202226"
BG_CARD = "#1A1B1E"
GRID_LINE = "#2E3138"
GRID_DOT = "#444851"

TEXT_PRIMARY = "#ECEFF4"
TEXT_SECONDARY = "#A3AAB5"
TEXT_MUTED = "#6E7681"

COLOR_HEADER = "#E0A44A"
COLOR_RODATA = "#D9B44A"
COLOR_CODE = "#58A6FF"
COLOR_DATA = "#4FB986"
COLOR_BSS = "#A78BFA"
COLOR_NON_ALLOC = "#5C6370"

COLOR_SEG_RO = "#D9A441"
COLOR_SEG_RX = "#4D9CE6"
COLOR_SEG_RW = "#46A879"

COLOR_ACCENT = "#58A6FF"
COLOR_DANGER = "#E06C75"
COLOR_WARNING = "#E5C07B"
COLOR_SUCCESS = "#56B682"
COLOR_PADDING = "#24272D"

FONT_SANS = "Sans"
FONT_MONO = "Monospace"

SAFE_X_MIN = -6.65
SAFE_X_MAX = 6.65
SAFE_Y_TOP = 3.55
SAFE_Y_BOTTOM = -3.55


def build_background_grid() -> VGroup:
    return VGroup()


class ChapterHUD(VGroup):

    CHAPTERS: Sequence[str] = (
        "1 / 5  —  On-Disk ELF Image & Sections",
        "2 / 5  —  MMU 4 KB Page Granularity & W^X",
        "3 / 5  —  Coalescing Sections into PT_LOAD Segments",
        "4 / 5  —  mmap() to Virtual Memory & .bss Zero-Fill",
        "5 / 5  —  Final Virtual Address Space & RIP Entry",
    )

    def __init__(self, active_index: int = 0) -> None:
        super().__init__()
        self.active_index = active_index
        title = Text(
            self.CHAPTERS[active_index],
            font=FONT_SANS,
            font_size=16,
            weight="BOLD",
            color=TEXT_PRIMARY,
        )
        title.move_to([0, 3.62, 0])

        underline = Line(
            [-6.4, 3.36, 0],
            [6.4, 3.36, 0],
            stroke_color=GRID_LINE,
            stroke_width=1.2,
        )
        self.title_txt = title
        self.underline = underline
        self.add(title, underline)

    def transition_to(self, scene: Scene, new_index: int, run_time: float = 0.40) -> None:
        updated = ChapterHUD(active_index=new_index)
        half = max(run_time * 0.5, 0.14)
        scene.play(FadeOut(self.title_txt), run_time=half)
        self.become(updated)
        scene.play(FadeIn(self.title_txt), run_time=half)
        self.active_index = new_index


class CaptionBanner(VGroup):

    def __init__(self, title_tag: str, message: str, tag_color: str = COLOR_ACCENT) -> None:
        super().__init__()
        top_line = Line(
            [-6.4, -3.26, 0],
            [6.4, -3.26, 0],
            stroke_color=GRID_LINE,
            stroke_width=1.0,
        )
        msg_txt = Text(message, font=FONT_SANS, font_size=15, color=TEXT_PRIMARY)
        if msg_txt.width > 12.6:
            msg_txt.scale_to_fit_width(12.6)
        msg_txt.move_to([0, -3.56, 0])

        self.top_line = top_line
        self.msg_txt = msg_txt
        self.add(top_line, msg_txt)

    def update_caption(
        self,
        scene: Scene,
        title_tag: str,
        message: str,
        tag_color: str = COLOR_ACCENT,
        run_time: float = 0.36,
    ) -> None:
        # делаем кросс-фейд вместо Transform, чтобы буквы не искажались
        updated = CaptionBanner(title_tag=title_tag, message=message, tag_color=tag_color)
        half = max(run_time * 0.45, 0.14)
        scene.play(FadeOut(self.msg_txt), run_time=half)
        self.become(updated)
        scene.play(FadeIn(self.msg_txt), run_time=half)


def make_glow_frame(target: VGroup, color: str = COLOR_ACCENT, buff: float = 0.06) -> VGroup:
    frame = SurroundingRectangle(
        target,
        color=color,
        buff=buff,
        corner_radius=0.03,
        stroke_width=2.0,
        stroke_opacity=0.95,
    )
    return VGroup(frame)


def make_bus_curve(
    start_point: Sequence[float],
    end_point: Sequence[float],
    color: str = COLOR_ACCENT,
    horizontal_pull: float = 1.6,
) -> CubicBezier:
    p0 = [start_point[0], start_point[1], 0.0]
    p3 = [end_point[0], end_point[1], 0.0]
    p1 = [p0[0] + horizontal_pull, p0[1], 0.0]
    p2 = [p3[0] - horizontal_pull, p3[1], 0.0]
    return CubicBezier(p0, p1, p2, p3, stroke_color=color, stroke_width=2.0, stroke_opacity=0.80)


def animate_bus_pulse(
    scene: Scene,
    curves: Sequence[CubicBezier],
    colors: Sequence[str],
    run_time: float = 0.95,
) -> None:
    packets = VGroup()
    animations = []
    for curve, col in zip(curves, colors):
        dot = Dot(point=curve.get_start(), radius=0.06, color=col)
        packets.add(dot)
        animations.append(MoveAlongPath(dot, curve, rate_func=rate_functions.ease_in_out_cubic))

    scene.add(packets)
    scene.play(AnimationGroup(*animations, lag_ratio=0.10), run_time=run_time)
    scene.play(FadeOut(packets), run_time=0.18)


def make_section_header_label(title: str, subtitle: str, accent: str) -> VGroup:
    t_main = Text(title, font=FONT_SANS, font_size=16, weight="BOLD", color=TEXT_PRIMARY)
    t_sub = Text(subtitle, font=FONT_MONO, font_size=11, color=TEXT_SECONDARY)
    return VGroup(t_main, t_sub).arrange(DOWN, aligned_edge=LEFT, buff=0.04)
