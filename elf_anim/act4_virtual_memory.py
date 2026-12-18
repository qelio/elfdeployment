from manim import (
    DOWN, LEFT, RIGHT, UP, Create, FadeIn, FadeOut, Indicate, LaggedStart, RoundedRectangle,
    Scene, Text, TransformFromCopy, VGroup,
)

from .act1_disk_view import DeploymentStageContext
from .components import SegmentCapsule, VirtualMemoryStack
from .models import DISK_SECTIONS, PT_LOAD_SEGMENTS, VIRTUAL_PAGES
from .theme import (
    BG_PANEL, COLOR_ACCENT, COLOR_BSS, COLOR_SEG_RO, COLOR_SEG_RW, COLOR_SEG_RX, FONT_MONO,
    FONT_SANS, TEXT_PRIMARY, animate_bus_pulse, make_bus_curve, make_glow_frame,
)


def ensure_segments_present(ctx: DeploymentStageContext) -> None:
    if ctx.segment_capsules is not None:
        return
    spec_by_key = {s.key: s for s in DISK_SECTIONS}
    capsules = []
    for seg in PT_LOAD_SEGMENTS:
        srcs = [spec_by_key[k] for k in seg.source_keys]
        capsules.append(SegmentCapsule(seg, srcs, width=3.80, height=1.32))
    vg = VGroup(*capsules).arrange(DOWN, buff=0.16).move_to([-0.10, -0.18, 0])
    ctx.segment_capsules = capsules
    ctx.segments_group = vg


def run_act4_virtual_memory(scene: Scene, ctx: DeploymentStageContext) -> DeploymentStageContext:
    ensure_segments_present(ctx)
    ctx.hud.transition_to(scene, new_index=3)
    ctx.caption.update_caption(
        scene, title_tag="EXECVE / MMAP",
        message="The kernel runs load_elf_binary() and allocates 4 KB-aligned virtual memory pages.",
        tag_color=COLOR_ACCENT,
    )

    vm_stack = VirtualMemoryStack(VIRTUAL_PAGES, width=3.48)
    vm_stack.move_to([4.38, -0.02, 0])
    for page in vm_stack.page_list:
        page.sync_payload_positions()

    scene.play(
        FadeIn(vm_stack.title_block, shift=DOWN * 0.15),
        LaggedStart(*[FadeIn(p, shift=LEFT * 0.22) for p in vm_stack.page_list], lag_ratio=0.15),
        run_time=1.05,
    )
    scene.wait(0.6)

    capsules = ctx.segment_capsules
    assert capsules is not None

    mmap_curves = []
    seg_colors = [COLOR_SEG_RO, COLOR_SEG_RX, COLOR_SEG_RW]
    mmap_messages = (
        (
            "MMAP 0x400000",
            "PT_LOAD #0 maps into page 0x400000 as [R--]; the remainder up to 4 KB is Page Padding.",
            COLOR_SEG_RO,
        ),
        (
            "MMAP 0x401000",
            "PT_LOAD #1 (.init + .text) maps into an isolated executable page at 0x401000 [R-X].",
            COLOR_SEG_RX,
        ),
        (
            "MMAP 0x402000",
            "PT_LOAD #2 copies p_filesz bytes (.data) from disk into page 0x402000 [RW-].",
            COLOR_SEG_RW,
        ),
    )

    for idx in range(3):
        tag, msg, col = mmap_messages[idx]
        ctx.caption.update_caption(scene, title_tag=tag, message=msg, tag_color=col, run_time=0.40)

        cap = capsules[idx]
        page = vm_stack.page_list[idx]

        bus = make_bus_curve(
            cap.outer.get_right(), page.frame.get_left(), color=col, horizontal_pull=0.35,
        )
        mmap_curves.append(bus)

        scene.play(Create(bus), run_time=0.45)
        animate_bus_pulse(scene, [bus], [col], run_time=0.75)

        if idx < 2:
            scene.play(
                TransformFromCopy(cap.chips, page.mapped_payload), FadeIn(page.padding_zone),
                page.frame.animate.set_stroke(color=col, width=2.0), run_time=0.80,
            )
            page.add(page.mapped_payload, page.padding_zone)
        else:
            # для третьего сегмента сначала копируем .data (p_filesz), а .bss разворачиваем отдельно
            scene.play(
                TransformFromCopy(cap.chips[0], page.mapped_payload),
                page.frame.animate.set_stroke(color=col, width=2.0), run_time=0.75,
            )
            page.add(page.mapped_payload)

        scene.wait(0.55)

    ctx.caption.update_caption(
        scene, title_tag="PADZERO .BSS",
        message="Expanding .bss: the kernel extends the segment to p_memsz and zero-fills 0x580 bytes (0x00).",
        tag_color=COLOR_BSS,
    )

    rw_page = vm_stack.page_list[2]
    bss_glow = make_glow_frame(rw_page.bss_payload, color=COLOR_BSS, buff=0.04)

    zero_callout_bg = RoundedRectangle(
        width=3.35, height=0.44, corner_radius=0.08, fill_color=BG_PANEL, fill_opacity=0.96,
        stroke_color=COLOR_BSS, stroke_width=1.6,
    )
    zero_callout_txt = Text(
        "memset(0x00): 0 B on disk -> 1408 B in RAM", font=FONT_MONO, font_size=10,
        weight="BOLD", color=COLOR_BSS,
    )
    if zero_callout_txt.width > 3.15:
        zero_callout_txt.scale_to_fit_width(3.15)
    zero_callout_txt.move_to(zero_callout_bg.get_center())
    zero_callout = VGroup(zero_callout_bg, zero_callout_txt)
    zero_callout.next_to(rw_page.frame, DOWN, buff=0.10)

    scene.play(
        FadeIn(rw_page.bss_payload, shift=DOWN * 0.18), Create(bss_glow),
        FadeIn(zero_callout, shift=UP * 0.10),
        Indicate(capsules[2].chips[1], color=COLOR_BSS, scale_factor=1.08), run_time=1.05,
    )
    rw_page.add(rw_page.bss_payload)

    scene.play(FadeIn(rw_page.padding_zone), run_time=0.50)
    rw_page.add(rw_page.padding_zone)
    scene.wait(2.2)

    scene.play(
        FadeOut(bss_glow), FadeOut(zero_callout),
        *[c.animate.set_stroke(opacity=0.35) for c in mmap_curves], run_time=0.65,
    )

    if ctx.segments_group is not None:
        ctx.segments_group.add(*mmap_curves)
    ctx.vm_stack = vm_stack
    return ctx
