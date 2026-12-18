from dataclasses import dataclass
from typing import Optional

from manim import (
    DOWN, LEFT, ORIGIN, RIGHT, UP, AnimationGroup, Arrow, Create, FadeIn, FadeOut, Indicate,
    LaggedStart, Line, RoundedRectangle, Scene, Text, VGroup,
)

from .components import DiskImageStack, InspectorCard, SegmentCapsule, VirtualMemoryStack
from .models import DISK_SECTIONS, ELF_ENTRY_POINT, ELF_MAGIC_BYTES
from .theme import (
    BG_PANEL, COLOR_ACCENT, COLOR_BSS, COLOR_CODE, COLOR_HEADER, COLOR_NON_ALLOC, FONT_MONO,
    FONT_SANS, GRID_DOT, TEXT_MUTED, TEXT_PRIMARY, TEXT_SECONDARY, CaptionBanner, ChapterHUD,
    build_background_grid, make_glow_frame,
)


@dataclass
class DeploymentStageContext:

    grid: VGroup
    hud: ChapterHUD
    caption: CaptionBanner
    disk_stack: DiskImageStack
    segments_group: Optional[VGroup] = None
    segment_capsules: Optional[list] = None
    vm_stack: Optional[VirtualMemoryStack] = None


def play_intro_title(scene: Scene, grid: VGroup) -> None:
    main_title = Text(
        "ELF Deployment in Virtual Memory", font=FONT_SANS, font_size=34, weight="BOLD",
        color=TEXT_PRIMARY,
    )
    if main_title.width > 12.2:
        main_title.scale_to_fit_width(12.2)
    main_title.move_to([0, 0.35, 0])

    subtitle = Text(
        "Transforming On-Disk Sections into PT_LOAD Segments",
        font=FONT_SANS, font_size=18, color=TEXT_SECONDARY,
    )
    if subtitle.width > 11.8:
        subtitle.scale_to_fit_width(11.8)
    subtitle.move_to([0, -0.35, 0])

    scene.play(FadeIn(main_title), FadeIn(subtitle), run_time=0.80)
    scene.wait(1.20)
    scene.play(FadeOut(VGroup(main_title, subtitle)), run_time=0.55)


def run_act1_disk_view(scene: Scene, with_intro: bool = True) -> DeploymentStageContext:
    grid = build_background_grid()
    if with_intro:
        play_intro_title(scene, grid)
    else:
        scene.add(grid)

    hud = ChapterHUD(active_index=0)
    caption = CaptionBanner(
        title_tag="DISK IMAGE",
        message="On disk, app.elf is a byte layout containing headers and logical sections.",
        tag_color=COLOR_HEADER,
    )

    disk_stack = DiskImageStack(DISK_SECTIONS, width=4.45)
    disk_stack.move_to([-3.55, 0.06, 0])

    scene.play(
        FadeIn(hud, shift=DOWN * 0.2), FadeIn(caption, shift=UP * 0.2), FadeIn(disk_stack.outer),
        FadeIn(disk_stack.title_bar), run_time=0.85,
    )

    scene.play(
        LaggedStart(*[FadeIn(blk, shift=RIGHT * 0.25) for blk in disk_stack.blocks], lag_ratio=0.11),
        run_time=1.85,
    )

    hdr_block = disk_stack.get_block("ehdr_pht")
    hdr_glow = make_glow_frame(hdr_block, color=COLOR_HEADER, buff=0.05)

    ehdr_card = InspectorCard(
        header="Elf64_Ehdr + Program Header Table (0x0000)",
        rows=(
            ("e_ident :", ELF_MAGIC_BYTES, "Magic '\\x7fELF', 64-bit, Little-Endian"),
            ("e_entry :", ELF_ENTRY_POINT, "Virtual start address (_start in .text)"),
            ("e_phoff :", "0x0040 (PHT)", "Segment table read by the OS kernel loader"),
            ("e_shoff :", "0x2880 (SHT)", "Section table at EOF (used by ld & gdb)"),
        ),
        accent_color=COLOR_HEADER,
        width=5.75,
    )
    ehdr_card.move_to([2.65, 1.15, 0])

    ptr_hdr = Arrow(
        hdr_block.get_right(), ehdr_card.bg.get_left() + UP * 0.55, buff=0.12, stroke_width=2.2,
        color=COLOR_HEADER, max_tip_length_to_length_ratio=0.12,
    )

    scene.play(Create(hdr_glow), Create(ptr_hdr), FadeIn(ehdr_card, shift=LEFT * 0.25), run_time=0.95)
    scene.wait(2.1)

    caption.update_caption(
        scene, title_tag="SECTIONS",
        message="Sections separate code (.text), constants (.rodata), data (.data/.bss), and symbols.",
        tag_color=COLOR_CODE,
    )

    code_block = disk_stack.get_block("text")
    bss_block = disk_stack.get_block("bss")
    sht_block = disk_stack.get_block("sht")

    bss_card = InspectorCard(
        header="Special Section: .bss (SHT_NOBITS)",
        rows=(
            ("Size on disk   :", "0 bytes (0x0000)", "No need to store kilobytes of zeros on disk"),
            ("Size in memory :", "1408 bytes (0x0580)", "Only the required memory size is recorded"),
            (".symtab + SHT  :", "No SHF_ALLOC flag", "Used by debuggers, NOT loaded into RAM"),
        ),
        accent_color=COLOR_BSS,
        width=5.75,
    )
    bss_card.move_to([2.65, -1.35, 0])

    bss_glow = make_glow_frame(bss_block, color=COLOR_BSS, buff=0.05)
    ptr_bss = Arrow(
        bss_block.get_right(), bss_card.bg.get_left() + UP * 0.25, buff=0.12, stroke_width=2.2,
        color=COLOR_BSS, max_tip_length_to_length_ratio=0.12,
    )

    scene.play(
        Indicate(code_block, color=COLOR_CODE, scale_factor=1.03), Create(bss_glow),
        Create(ptr_bss), FadeIn(bss_card, shift=LEFT * 0.25), run_time=1.05,
    )
    scene.wait(2.2)

    non_alloc_group = VGroup(disk_stack.get_block("symtab"), sht_block)
    non_alloc_glow = make_glow_frame(non_alloc_group, color=COLOR_NON_ALLOC, buff=0.05)
    scene.play(Create(non_alloc_glow), run_time=0.55)
    scene.wait(1.3)

    scene.play(
        FadeOut(VGroup(hdr_glow, ptr_hdr, ehdr_card, bss_glow, ptr_bss, bss_card, non_alloc_glow)),
        run_time=0.75,
    )

    return DeploymentStageContext(grid=grid, hud=hud, caption=caption, disk_stack=disk_stack)
