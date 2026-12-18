from manim import (
    DOWN, LEFT, RIGHT, UP, Arrow, Create, FadeIn, FadeOut, Flash, Indicate, RoundedRectangle,
    Scene, Text, Transform, VGroup,
)

from .act1_disk_view import DeploymentStageContext
from .components import CpuMmuWidget
from .models import ELF_ENTRY_POINT
from .theme import (
    BG_PANEL, BG_PANEL_ALT, COLOR_ACCENT, COLOR_BSS, COLOR_CODE, COLOR_HEADER, COLOR_SEG_RO,
    COLOR_SEG_RW, COLOR_SEG_RX, COLOR_SUCCESS, FONT_MONO, FONT_SANS, GRID_DOT, TEXT_PRIMARY,
    TEXT_SECONDARY, animate_bus_pulse, make_bus_curve, make_glow_frame,
)


def run_act5_finale(scene: Scene, ctx: DeploymentStageContext) -> None:
    assert ctx.vm_stack is not None

    ctx.hud.transition_to(scene, new_index=4)
    ctx.caption.update_caption(
        scene, title_tag="ENTRY POINT",
        message="Deployment complete: the kernel reads e_entry (0x401040) from ELF Header and sets RIP.",
        tag_color=COLOR_SUCCESS,
    )

    if ctx.segments_group is not None:
        scene.play(FadeOut(ctx.segments_group), run_time=0.65)

    cpu_boot = CpuMmuWidget(
        rip_value="0x000000", mmu_status="W^X VERIFIED: R-- | R-X | RW-",
        status_color=COLOR_SUCCESS, width=3.85,
    )
    cpu_boot.move_to([-0.10, 1.85, 0])

    summary_bg = RoundedRectangle(
        width=3.95, height=3.05, corner_radius=0.12, fill_color=BG_PANEL_ALT, fill_opacity=0.95,
        stroke_color=GRID_DOT, stroke_width=1.5,
    )
    summary_bg.move_to([-0.10, -0.45, 0])

    s_hdr = Text("Transformation Summary", font=FONT_SANS, font_size=15, weight="BOLD", color=COLOR_ACCENT)
    s_hdr.move_to(summary_bg.get_top() + DOWN * 0.28)

    bullets = (
        ("On Disk:", "9 sections + SHT (11.4 KB)", COLOR_HEADER),
        ("Skipped:", ".symtab, .strtab, SHT", TEXT_SECONDARY),
        ("Segments:", "3x PT_LOAD (R--, R-X, RW-)", COLOR_CODE),
        ("Pages:", "3x 4 KB (0x400000..0x402FFF)", COLOR_SUCCESS),
        (".bss Section:", "0 B on disk -> 1408 B zeros", COLOR_BSS),
    )
    b_rows = VGroup()
    for b_key, b_val, b_col in bullets:
        t_k = Text(b_key, font=FONT_MONO, font_size=11, weight="BOLD", color=b_col)
        t_v = Text(b_val, font=FONT_SANS, font_size=11, color=TEXT_PRIMARY)
        pair = VGroup(t_k, t_v).arrange(DOWN, aligned_edge=LEFT, buff=0.02)
        if pair.width > 3.55:
            pair.scale_to_fit_width(3.55)
        b_rows.add(pair)

    b_rows.arrange(DOWN, aligned_edge=LEFT, buff=0.11)
    b_rows.next_to(s_hdr, DOWN, buff=0.16)
    b_rows.align_to(summary_bg.get_left() + RIGHT * 0.20, LEFT)
    summary_card = VGroup(summary_bg, s_hdr, b_rows)

    p0_bus = make_bus_curve(
        ctx.disk_stack.get_block("rodata").get_right(),
        ctx.vm_stack.page_list[0].frame.get_left(),
        color=COLOR_SEG_RO,
        horizontal_pull=1.5,
    ).set_stroke(opacity=0.22)
    p1_bus = make_bus_curve(
        ctx.disk_stack.get_block("text").get_right(),
        ctx.vm_stack.page_list[1].frame.get_left(),
        color=COLOR_SEG_RX,
        horizontal_pull=1.5,
    ).set_stroke(opacity=0.22)
    p2_bus = make_bus_curve(
        ctx.disk_stack.get_block("data").get_right(),
        ctx.vm_stack.page_list[2].frame.get_left(),
        color=COLOR_SEG_RW,
        horizontal_pull=1.5,
    ).set_stroke(opacity=0.22)
    bridges = VGroup(p0_bus, p1_bus, p2_bus)

    scene.play(
        FadeIn(bridges), FadeIn(cpu_boot, shift=DOWN * 0.18),
        FadeIn(summary_card, shift=UP * 0.18), run_time=0.95,
    )

    ehdr_blk = ctx.disk_stack.get_block("ehdr_pht")
    entry_bus = make_bus_curve(
        ehdr_blk.get_right(), cpu_boot.bg.get_left(), color=COLOR_HEADER, horizontal_pull=0.75,
    )

    cpu_running = CpuMmuWidget(
        rip_value=ELF_ENTRY_POINT, mmu_status="EXECUTING _start IN .text",
        status_color=COLOR_ACCENT, width=3.85,
    )
    cpu_running.move_to(cpu_boot.get_center())

    code_page = ctx.vm_stack.page_list[1]
    rip_arrow = Arrow(
        cpu_boot.bg.get_right(), code_page.mapped_payload.get_left(), buff=0.12,
        stroke_width=2.8, color=COLOR_ACCENT, max_tip_length_to_length_ratio=0.14,
    )
    code_glow = make_glow_frame(code_page.frame, color=COLOR_ACCENT, buff=0.05)

    scene.play(Create(entry_bus), run_time=0.45)
    animate_bus_pulse(scene, [entry_bus], [COLOR_HEADER], run_time=0.75)

    scene.play(
        Transform(cpu_boot, cpu_running), Create(rip_arrow), Create(code_glow),
        Indicate(code_page.mapped_payload, color=COLOR_ACCENT, scale_factor=1.04), run_time=1.05,
    )
    scene.wait(3.0)
