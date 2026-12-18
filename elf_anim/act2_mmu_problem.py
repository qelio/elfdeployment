from manim import (
    DOWN, LEFT, RIGHT, UP, Arrow, Create, FadeIn, FadeOut, Flash, Indicate, RoundedRectangle,
    Scene, Text, Transform, VGroup,
)

from .act1_disk_view import DeploymentStageContext
from .components import CpuMmuWidget, PermissionBadge
from .theme import (
    BG_CARD, BG_PANEL, BG_PANEL_ALT, COLOR_ACCENT, COLOR_CODE, COLOR_DANGER, COLOR_DATA,
    COLOR_HEADER, COLOR_RODATA, COLOR_SUCCESS, FONT_MONO, FONT_SANS, GRID_DOT, TEXT_MUTED,
    TEXT_PRIMARY, TEXT_SECONDARY, make_glow_frame,
)


def run_act2_mmu_problem(scene: Scene, ctx: DeploymentStageContext) -> DeploymentStageContext:
    ctx.hud.transition_to(scene, new_index=1)
    ctx.caption.update_caption(
        scene, title_tag="MMU 4 KB",
        message="Why doesn't the kernel load sections directly? The MMU only sets permissions per 4 KB page.",
        tag_color=COLOR_ACCENT,
    )

    mmu_ok = CpuMmuWidget(
        rip_value="0x000000", mmu_status="MMU PAGE SIZE = 4096 B (0x1000)",
        status_color=COLOR_ACCENT, width=4.35,
    )
    mmu_ok.move_to([3.05, 2.22, 0])

    demo_frame = RoundedRectangle(
        width=5.45, height=2.85, corner_radius=0.14, fill_color=BG_PANEL, fill_opacity=0.93,
        stroke_color=GRID_DOT, stroke_width=1.8,
    )
    demo_frame.move_to([2.95, -0.35, 0])

    page_hdr = Text(
        "Single Virtual Memory Page: 0x400000 .. 0x400FFF (4 KB)", font=FONT_MONO,
        font_size=12, weight="BOLD", color=TEXT_PRIMARY,
    )
    if page_hdr.width > 5.05:
        page_hdr.scale_to_fit_width(5.05)
    page_hdr.move_to(demo_frame.get_top() + DOWN * 0.26)

    perm_label = Text("Single PTE Page Flags:", font=FONT_SANS, font_size=12, color=TEXT_SECONDARY)
    page_badge = PermissionBadge("---", scale_factor=0.95)
    perm_bar = VGroup(perm_label, page_badge).arrange(RIGHT, buff=0.18)
    perm_bar.move_to(demo_frame.get_top() + DOWN * 0.64)

    scene.play(
        FadeIn(mmu_ok, shift=DOWN * 0.2), FadeIn(demo_frame), FadeIn(page_hdr), FadeIn(perm_bar),
        run_time=0.95,
    )
    scene.wait(0.8)

    ctx.caption.update_caption(
        scene, title_tag="CONFLICT",
        message="Packing .text (R-X) and .data (RW-) into one 4 KB page forces RWX permissions!",
        tag_color=COLOR_DANGER,
    )

    naive_ro = RoundedRectangle(
        width=4.95, height=0.46, corner_radius=0.07, fill_color=COLOR_RODATA, fill_opacity=0.22,
        stroke_color=COLOR_RODATA, stroke_width=1.5,
    )
    naive_ro_txt = Text(".rodata (688 B)  — needs Read [R--]", font=FONT_MONO, font_size=11, color=TEXT_PRIMARY)

    naive_tx = RoundedRectangle(
        width=4.95, height=0.54, corner_radius=0.07, fill_color=COLOR_CODE, fill_opacity=0.22,
        stroke_color=COLOR_CODE, stroke_width=1.5,
    )
    naive_tx_txt = Text(".text (1728 B)   — needs Execute [R-X]", font=FONT_MONO, font_size=11, color=TEXT_PRIMARY)

    naive_dt = RoundedRectangle(
        width=4.95, height=0.48, corner_radius=0.07, fill_color=COLOR_DATA, fill_opacity=0.22,
        stroke_color=COLOR_DATA, stroke_width=1.5,
    )
    naive_dt_txt = Text(".data (896 B)    — needs Write [RW-]", font=FONT_MONO, font_size=11, color=TEXT_PRIMARY)

    packed_rows = VGroup()
    for rect, lbl in ((naive_ro, naive_ro_txt), (naive_tx, naive_tx_txt), (naive_dt, naive_dt_txt)):
        lbl.move_to(rect.get_center())
        packed_rows.add(VGroup(rect, lbl))

    packed_rows.arrange(DOWN, buff=0.10)
    packed_rows.move_to(demo_frame.get_bottom() + UP * 1.02)

    src_ro = ctx.disk_stack.get_block("rodata")
    src_tx = ctx.disk_stack.get_block("text")
    src_dt = ctx.disk_stack.get_block("data")

    arr_1 = Arrow(src_ro.get_right(), packed_rows[0].get_left(), buff=0.12, stroke_width=2.0, color=COLOR_RODATA)
    arr_2 = Arrow(src_tx.get_right(), packed_rows[1].get_left(), buff=0.12, stroke_width=2.0, color=COLOR_CODE)
    arr_3 = Arrow(src_dt.get_right(), packed_rows[2].get_left(), buff=0.12, stroke_width=2.0, color=COLOR_DATA)

    scene.play(Create(arr_1), FadeIn(packed_rows[0], shift=RIGHT * 0.2), run_time=0.65)
    scene.play(Create(arr_2), FadeIn(packed_rows[1], shift=RIGHT * 0.2), run_time=0.65)
    scene.play(Create(arr_3), FadeIn(packed_rows[2], shift=RIGHT * 0.2), run_time=0.65)

    rwx_badge = PermissionBadge("RWX", scale_factor=0.95)
    rwx_badge.move_to(page_badge.get_center())

    mmu_fault = CpuMmuWidget(
        rip_value="FAULT!", mmu_status="W^X VIOLATION: WRITE + EXEC!", status_color=COLOR_DANGER,
        width=4.35,
    )
    mmu_fault.move_to(mmu_ok.get_center())

    danger_glow = make_glow_frame(demo_frame, color=COLOR_DANGER, buff=0.06)

    warn_banner = RoundedRectangle(
        width=5.45, height=0.52, corner_radius=0.10, fill_color=COLOR_DANGER, fill_opacity=0.20,
        stroke_color=COLOR_DANGER, stroke_width=1.8,
    )
    warn_txt = Text(
        "W^X VIOLATION: executable code page becomes writable!", font=FONT_SANS,
        font_size=12, weight="BOLD", color=COLOR_DANGER,
    )
    if warn_txt.width > 5.15:
        warn_txt.scale_to_fit_width(5.15)
    warn_txt.move_to(warn_banner.get_center())
    warn_box = VGroup(warn_banner, warn_txt).next_to(demo_frame, DOWN, buff=0.16)

    scene.play(
        Transform(page_badge, rwx_badge), Transform(mmu_ok, mmu_fault), Create(danger_glow),
        FadeIn(warn_box, shift=UP * 0.12),
        Flash(rwx_badge.get_center(), color=COLOR_DANGER, flash_radius=0.45), run_time=0.95,
    )
    scene.wait(2.2)

    ctx.caption.update_caption(
        scene, title_tag="SOLUTION",
        message="Solution: the linker groups sections with matching permissions into PT_LOAD segments in PHT.",
        tag_color=COLOR_SUCCESS,
    )

    solution_card = RoundedRectangle(
        width=5.45, height=1.55, corner_radius=0.12, fill_color=BG_PANEL_ALT, fill_opacity=0.96,
        stroke_color=COLOR_SUCCESS, stroke_width=2.0,
    )
    solution_card.move_to([2.95, -0.35, 0])

    sol_t1 = Text("Two Views of One ELF File:", font=FONT_SANS, font_size=15, weight="BOLD", color=COLOR_SUCCESS)
    sol_t2 = Text("1. SHT (Sections) -> for compiler & linker (ld)", font=FONT_MONO, font_size=11, color=TEXT_SECONDARY)
    sol_t3 = Text("2. PHT (Segments) -> page-aligned PT_LOAD groups for kernel", font=FONT_MONO, font_size=11, color=TEXT_PRIMARY)
    sol_stack = VGroup(sol_t1, sol_t2, sol_t3).arrange(DOWN, aligned_edge=LEFT, buff=0.14)
    if sol_stack.width > 5.05:
        sol_stack.scale_to_fit_width(5.05)
    sol_stack.move_to(solution_card.get_center())
    sol_group = VGroup(solution_card, sol_stack)

    mmu_ready = CpuMmuWidget(
        rip_value="0x000000", mmu_status="KERNEL READS PHT (Elf64_Phdr)",
        status_color=COLOR_SUCCESS, width=4.35,
    )
    mmu_ready.move_to(mmu_ok.get_center())

    scene.play(
        FadeOut(VGroup(arr_1, arr_2, arr_3, packed_rows, danger_glow, warn_box, demo_frame, page_hdr, perm_bar)),
        Transform(mmu_ok, mmu_ready), FadeIn(sol_group, shift=UP * 0.15),
        Indicate(ctx.disk_stack.get_block("ehdr_pht"), color=COLOR_HEADER, scale_factor=1.04),
        run_time=1.0,
    )
    scene.wait(2.2)

    scene.play(FadeOut(mmu_ok), FadeOut(sol_group), run_time=0.65)

    return ctx
