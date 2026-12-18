from typing import Dict, List

from manim import (
    DOWN, LEFT, RIGHT, UP, AnimationGroup, Create, FadeIn, FadeOut, Indicate, LaggedStart,
    RoundedRectangle, Scene, Text, TransformFromCopy, VGroup,
)

from .act1_disk_view import DeploymentStageContext
from .components import PhdrDescriptorCard, SegmentCapsule
from .models import DISK_SECTIONS, PT_LOAD_SEGMENTS, ElfSectionSpec
from .theme import (
    BG_PANEL, COLOR_ACCENT, COLOR_BSS, COLOR_NON_ALLOC, COLOR_SEG_RO, COLOR_SEG_RW, COLOR_SEG_RX,
    FONT_MONO, FONT_SANS, GRID_DOT, TEXT_MUTED, TEXT_PRIMARY, TEXT_SECONDARY, animate_bus_pulse,
    make_bus_curve, make_glow_frame,
)


def run_act3_section_to_segment(scene: Scene, ctx: DeploymentStageContext) -> DeploymentStageContext:
    ctx.hud.transition_to(scene, new_index=2)
    ctx.caption.update_caption(
        scene, title_tag="FILTERING",
        message="Step 1: Sections without SHF_ALLOC (.symtab, .strtab, and SHT) are skipped and stay on disk.",
        tag_color=COLOR_NON_ALLOC,
    )

    scene.play(ctx.disk_stack.animate.scale(0.90).move_to([-4.55, 0.05, 0]), run_time=0.85)

    # секции без SHF_ALLOC не грузятся в память, оставляем их полупрозрачными на диске
    sym_blk = ctx.disk_stack.get_block("symtab")
    sht_blk = ctx.disk_stack.get_block("sht")

    stay_tag_bg = RoundedRectangle(
        width=2.35, height=0.44, corner_radius=0.08, fill_color=BG_PANEL, fill_opacity=0.95,
        stroke_color=COLOR_NON_ALLOC, stroke_width=1.4,
    )
    stay_tag_txt = Text(
        "Stays on disk\n(ignored by kernel)", font=FONT_SANS, font_size=10,
        color=TEXT_MUTED,
    )
    stay_tag_txt.move_to(stay_tag_bg.get_center())
    stay_badge = VGroup(stay_tag_bg, stay_tag_txt)
    stay_badge.next_to(VGroup(sym_blk, sht_blk), RIGHT, buff=0.18)

    scene.play(
        sym_blk.animate.set_opacity(0.32), sht_blk.animate.set_opacity(0.32),
        FadeIn(stay_badge, shift=RIGHT * 0.15), run_time=0.90,
    )
    scene.wait(1.4)
    scene.play(FadeOut(stay_badge), run_time=0.45)

    spec_by_key: Dict[str, ElfSectionSpec] = {s.key: s for s in DISK_SECTIONS}

    col2_title = Text(
        "PHT Segments (Execution View)", font=FONT_SANS, font_size=15, weight="BOLD",
        color=TEXT_PRIMARY,
    )
    col2_sub = Text(
        "Grouped by MMU permissions (W^X)", font=FONT_MONO, font_size=11, color=COLOR_ACCENT,
    )
    col2_hdr = VGroup(col2_title, col2_sub).arrange(DOWN, aligned_edge=LEFT, buff=0.04)

    col3_title = Text(
        "Program Header Table Entries", font=FONT_SANS, font_size=15, weight="BOLD",
        color=TEXT_PRIMARY,
    )
    col3_sub = Text(
        "Instructions for kernel mmap()", font=FONT_MONO, font_size=11, color=TEXT_SECONDARY,
    )
    col3_hdr = VGroup(col3_title, col3_sub).arrange(DOWN, aligned_edge=LEFT, buff=0.04)

    capsules: List[SegmentCapsule] = []
    phdr_cards: List[PhdrDescriptorCard] = []

    for seg in PT_LOAD_SEGMENTS:
        srcs = [spec_by_key[k] for k in seg.source_keys]
        cap = SegmentCapsule(seg, srcs, width=3.80, height=1.32)
        card = PhdrDescriptorCard(seg, width=3.85)
        capsules.append(cap)
        phdr_cards.append(card)

    capsules_vgroup = VGroup(*capsules).arrange(DOWN, buff=0.16)
    capsules_vgroup.move_to([-0.10, -0.18, 0])
    col2_hdr.next_to(capsules_vgroup, UP, buff=0.18)
    col2_hdr.align_to(capsules_vgroup.get_left(), LEFT)

    phdr_vgroup = VGroup(*phdr_cards)
    for idx, card in enumerate(phdr_cards):
        card.move_to([4.25, capsules[idx].get_center()[1], 0])
    col3_hdr.next_to(phdr_vgroup, UP, buff=0.30)
    col3_hdr.align_to(phdr_vgroup.get_left(), LEFT)

    scene.play(FadeIn(col2_hdr, shift=DOWN * 0.12), FadeIn(col3_hdr, shift=DOWN * 0.12), run_time=0.65)

    seg_captions = (
        (
            "PT_LOAD #0",
            "ELF Header, PHT, .rodata, and .eh_frame share [R--] -> merged into PT_LOAD #0.",
            COLOR_SEG_RO,
        ),
        (
            "PT_LOAD #1",
            "Executable sections .init, .plt, and .text share [R-X] -> merged into PT_LOAD #1.",
            COLOR_SEG_RX,
        ),
        (
            "PT_LOAD #2",
            "Writable sections .data and .bss share [RW-] -> merged into PT_LOAD #2.",
            COLOR_SEG_RW,
        ),
    )

    all_merge_curves = VGroup()

    for idx, seg in enumerate(PT_LOAD_SEGMENTS):
        tag, msg, col = seg_captions[idx]
        ctx.caption.update_caption(scene, title_tag=tag, message=msg, tag_color=col, run_time=0.40)

        source_blocks = [ctx.disk_stack.get_block(k) for k in seg.source_keys]
        src_group = VGroup(*source_blocks)
        src_glow = make_glow_frame(src_group, color=col, buff=0.04)

        target_cap = capsules[idx]
        target_card = phdr_cards[idx]

        seg_curves = [
            make_bus_curve(
                blk.get_right(), target_cap.outer.get_left(), color=col, horizontal_pull=0.42,
            )
            for blk in source_blocks
        ]
        curves_vg = VGroup(*seg_curves)
        all_merge_curves.add(curves_vg)

        scene.play(
            Create(src_glow), LaggedStart(*[Create(c) for c in seg_curves], lag_ratio=0.15),
            run_time=0.75,
        )

        morph_anims = [
            TransformFromCopy(source_blocks[i], target_cap.chips[i])
            for i in range(len(source_blocks))
        ]
        scene.play(
            FadeIn(target_cap.outer), FadeIn(target_cap.seg_title), FadeIn(target_cap.badge),
            FadeIn(target_cap.meta_line), AnimationGroup(*morph_anims, lag_ratio=0.10),
            run_time=0.95,
        )

        scene.play(
            FadeIn(target_card, shift=LEFT * 0.22), FadeOut(src_glow),
            curves_vg.animate.set_stroke(opacity=0.32), run_time=0.65,
        )
        scene.wait(0.85)

    ctx.caption.update_caption(
        scene, title_tag="FILESZ < MEMSZ",
        message="Notice PT_LOAD #2: p_filesz = 0x380 (.data), while p_memsz = 0x900 (+0x580 for .bss).",
        tag_color=COLOR_BSS,
    )
    bss_card_glow = make_glow_frame(phdr_cards[2], color=COLOR_BSS, buff=0.06)
    scene.play(
        Create(bss_card_glow),
        Indicate(capsules[2].chips[1], color=COLOR_BSS, scale_factor=1.08),
        Indicate(phdr_cards[2].line2, color=COLOR_BSS, scale_factor=1.05), run_time=1.05,
    )
    scene.wait(2.1)

    scene.play(
        FadeOut(bss_card_glow), FadeOut(col3_hdr), FadeOut(phdr_vgroup, shift=RIGHT * 0.25),
        run_time=0.75,
    )

    ctx.segments_group = VGroup(col2_hdr, capsules_vgroup, all_merge_curves)
    ctx.segment_capsules = capsules
    return ctx
