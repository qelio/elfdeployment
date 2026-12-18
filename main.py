from manim import Scene, config

from elf_anim.act1_disk_view import DeploymentStageContext, run_act1_disk_view
from elf_anim.act2_mmu_problem import run_act2_mmu_problem
from elf_anim.act3_section_to_segment import run_act3_section_to_segment
from elf_anim.act4_virtual_memory import ensure_segments_present, run_act4_virtual_memory
from elf_anim.act5_finale import run_act5_finale
from elf_anim.components import DiskImageStack, VirtualMemoryStack
from elf_anim.models import DISK_SECTIONS, VIRTUAL_PAGES
from elf_anim.theme import (BG_DARK, COLOR_ACCENT, CaptionBanner, ChapterHUD, build_background_grid)

config.background_color = BG_DARK


class ELFDeploymentScene(Scene):

    def construct(self) -> None:
        ctx = run_act1_disk_view(self, with_intro=True)
        ctx = run_act2_mmu_problem(self, ctx)
        ctx = run_act3_section_to_segment(self, ctx)
        ctx = run_act4_virtual_memory(self, ctx)
        run_act5_finale(self, ctx)


def _build_base_stage(scene: Scene, chapter_idx: int, compact_disk: bool = False) -> DeploymentStageContext:
    grid = build_background_grid()
    hud = ChapterHUD(active_index=chapter_idx)
    caption = CaptionBanner(title_tag="PREVIEW", message="Previewing act...", tag_color=COLOR_ACCENT)
    disk_stack = DiskImageStack(DISK_SECTIONS, width=4.45)
    if compact_disk:
        disk_stack.scale(0.90).move_to([-4.55, 0.05, 0])
        disk_stack.get_block("symtab").set_opacity(0.32)
        disk_stack.get_block("sht").set_opacity(0.32)
    else:
        disk_stack.move_to([-3.55, 0.06, 0])

    scene.add(grid, hud, caption, disk_stack)
    return DeploymentStageContext(grid=grid, hud=hud, caption=caption, disk_stack=disk_stack)


class Act1DiskScene(Scene):

    def construct(self) -> None:
        run_act1_disk_view(self, with_intro=True)


class Act2MMUScene(Scene):

    def construct(self) -> None:
        ctx = _build_base_stage(self, chapter_idx=1, compact_disk=False)
        run_act2_mmu_problem(self, ctx)


class Act3SegmentsScene(Scene):

    def construct(self) -> None:
        ctx = _build_base_stage(self, chapter_idx=2, compact_disk=False)
        run_act3_section_to_segment(self, ctx)


class Act4VirtualMemoryScene(Scene):

    def construct(self) -> None:
        ctx = _build_base_stage(self, chapter_idx=3, compact_disk=True)
        ensure_segments_present(ctx)
        assert ctx.segments_group is not None
        self.add(ctx.segments_group)
        run_act4_virtual_memory(self, ctx)


class Act5FinaleScene(Scene):

    def construct(self) -> None:
        ctx = _build_base_stage(self, chapter_idx=4, compact_disk=True)
        vm_stack = VirtualMemoryStack(VIRTUAL_PAGES, width=3.48).move_to([4.38, -0.02, 0])
        for idx, page in enumerate(vm_stack.page_list):
            page.sync_payload_positions()
            page.add(page.mapped_payload, page.padding_zone)
            if idx == 2:
                page.add(page.bss_payload)
        self.add(vm_stack)
        ctx.vm_stack = vm_stack
        run_act5_finale(self, ctx)
