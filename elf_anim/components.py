from typing import Dict, Sequence, Tuple

from manim import (
    DOWN, LEFT, ORIGIN, RIGHT, UL, UP, UR, DashedLine, DashedVMobject, Line, Rectangle,
    RoundedRectangle, Text, VGroup,
)

from .models import ElfSectionSpec, ElfSegmentSpec, VirtualPageSpec
from .theme import (
    BG_CARD, BG_DARK, BG_PANEL, BG_PANEL_ALT, COLOR_ACCENT, COLOR_BSS, COLOR_CODE, COLOR_DANGER,
    COLOR_DATA, COLOR_HEADER, COLOR_NON_ALLOC, COLOR_PADDING, COLOR_RODATA, COLOR_SUCCESS,
    FONT_MONO, FONT_SANS, GRID_DOT, GRID_LINE, TEXT_MUTED, TEXT_PRIMARY, TEXT_SECONDARY,
)


class PermissionBadge(VGroup):

    def __init__(self, perms: str, scale_factor: float = 1.0) -> None:
        super().__init__()
        self.perms = perms
        is_violation = perms == "RWX"

        bit_colors = {
            "R": COLOR_DANGER if is_violation else COLOR_RODATA,
            "W": COLOR_DANGER if is_violation else COLOR_DATA,
            "X": COLOR_DANGER if is_violation else COLOR_CODE,
        }

        cells = VGroup()
        for idx, expected in enumerate(("R", "W", "X")):
            ch = perms[idx] if idx < len(perms) else "-"
            active = ch == expected
            col = bit_colors[expected] if active else TEXT_MUTED

            box = RoundedRectangle(
                width=0.25, height=0.25, corner_radius=0.05,
                fill_color=col if active else BG_DARK, fill_opacity=0.24 if active else 0.65,
                stroke_color=col if active else GRID_DOT, stroke_width=1.4 if active else 0.8,
            )
            txt = Text(
                ch, font=FONT_MONO, font_size=12, weight="BOLD" if active else "NORMAL",
                color=col if active else TEXT_MUTED,
            )
            txt.move_to(box.get_center())
            cells.add(VGroup(box, txt))

        cells.arrange(RIGHT, buff=0.04)
        self.cells = cells
        self.add(cells)
        if scale_factor != 1.0:
            self.scale(scale_factor)


class DiskSectionBlock(VGroup):

    def __init__(self, spec: ElfSectionSpec, width: float = 4.10) -> None:
        super().__init__()
        self.spec = spec
        height = spec.visual_height

        base_rect = RoundedRectangle(
            width=width, height=height, corner_radius=0.03,
            fill_color=BG_PANEL_ALT if spec.shf_alloc else BG_CARD,
            fill_opacity=0.16 if spec.is_nobits else (0.92 if spec.shf_alloc else 0.65),
            stroke_color=spec.color, stroke_width=1.4 if spec.shf_alloc else 1.0,
        )

        if spec.is_nobits:
            outline = DashedVMobject(
                RoundedRectangle(
                    width=width, height=height, corner_radius=0.03, stroke_color=spec.color,
                    stroke_width=1.5,
                ),
                num_dashes=28,
            )
            outline.move_to(base_rect.get_center())
            base_rect.set_stroke(opacity=0.0)
            frame_visual = VGroup(base_rect, outline)
        else:
            frame_visual = VGroup(base_rect)

        offset_txt = Text(
            spec.file_offset, font=FONT_MONO, font_size=11,
            color=TEXT_SECONDARY if spec.shf_alloc else TEXT_MUTED,
        )
        offset_txt.next_to(base_rect.get_left(), RIGHT, buff=0.18)

        name_txt = Text(
            spec.name, font=FONT_MONO, font_size=13, weight="BOLD",
            color=TEXT_PRIMARY if spec.shf_alloc else TEXT_SECONDARY,
        )
        if name_txt.width > 1.75:
            name_txt.scale_to_fit_width(1.75)

        size_str = "0 B on disk!" if spec.is_nobits else spec.file_size_label.split(" ")[0]
        size_txt = Text(
            size_str, font=FONT_MONO, font_size=10,
            color=COLOR_BSS if spec.is_nobits else TEXT_MUTED,
        )

        if height >= 0.42:
            mid_group = VGroup(name_txt, size_txt).arrange(DOWN, aligned_edge=LEFT, buff=0.03)
        else:
            mid_group = VGroup(name_txt, size_txt).arrange(RIGHT, buff=0.10)
            if mid_group.width > 2.25:
                mid_group.scale_to_fit_width(2.25)

        mid_group.next_to(offset_txt, RIGHT, buff=0.16)

        perm_badge = PermissionBadge(spec.perms, scale_factor=0.82)
        perm_badge.next_to(base_rect.get_right(), LEFT, buff=0.12)

        self.base_rect = base_rect
        self.frame_visual = frame_visual
        self.offset_txt = offset_txt
        self.mid_group = mid_group
        self.perm_badge = perm_badge

        self.add(frame_visual, offset_txt, mid_group, perm_badge)


class DiskImageStack(VGroup):

    def __init__(self, sections: Sequence[ElfSectionSpec], width: float = 4.35) -> None:
        super().__init__()
        self.sections = sections
        self.block_map: Dict[str, DiskSectionBlock] = {}

        blocks = VGroup()
        for spec in sections:
            blk = DiskSectionBlock(spec, width=width - 0.24)
            self.block_map[spec.key] = blk
            blocks.add(blk)

        blocks.arrange(DOWN, buff=0.065)

        container_height = blocks.height + 0.64
        outer = RoundedRectangle(
            width=width, height=container_height, corner_radius=0.04, fill_color=BG_PANEL,
            fill_opacity=0.90, stroke_color=GRID_DOT, stroke_width=1.3,
        )

        title_bg = Rectangle(
            width=width - 0.16, height=0.36, fill_color=BG_CARD, fill_opacity=0.95,
            stroke_color=GRID_LINE, stroke_width=1.0,
        )
        title_bg.move_to(outer.get_top() + DOWN * 0.25)

        title_txt = Text("Disk Image: app.elf", font=FONT_MONO, font_size=12, weight="BOLD", color=TEXT_PRIMARY)
        title_txt.move_to(title_bg.get_left() + RIGHT * 0.14)
        title_txt.align_to(title_bg.get_left() + RIGHT * 0.14, LEFT)

        size_tag = Text("11.4 KB", font=FONT_MONO, font_size=11, color=TEXT_SECONDARY)
        size_tag.move_to(title_bg.get_right() + LEFT * 0.42)

        blocks.next_to(title_bg, DOWN, buff=0.10)

        self.outer = outer
        self.title_bar = VGroup(title_bg, title_txt, size_tag)
        self.blocks = blocks
        self.add(outer, self.title_bar, blocks)

    def get_block(self, key: str) -> DiskSectionBlock:
        return self.block_map[key]


class InspectorCard(VGroup):

    def __init__(
        self,
        header: str,
        rows: Sequence[Tuple[str, str, str]],
        accent_color: str = COLOR_ACCENT,
        width: float = 5.4,
    ) -> None:
        super().__init__()
        row_groups = VGroup()
        for field_name, field_val, field_note in rows:
            k_txt = Text(field_name, font=FONT_MONO, font_size=12, weight="BOLD", color=accent_color)
            v_txt = Text(field_val, font=FONT_MONO, font_size=12, color=TEXT_PRIMARY)
            n_txt = Text(field_note, font=FONT_SANS, font_size=11, color=TEXT_SECONDARY)

            line_top = VGroup(k_txt, v_txt).arrange(RIGHT, buff=0.16)
            item = VGroup(line_top, n_txt).arrange(DOWN, aligned_edge=LEFT, buff=0.03)
            if item.width > width - 0.42:
                item.scale_to_fit_width(width - 0.42)
            row_groups.add(item)

        row_groups.arrange(DOWN, aligned_edge=LEFT, buff=0.13)

        card_height = row_groups.height + 0.78
        bg = RoundedRectangle(
            width=width, height=card_height, corner_radius=0.12, fill_color=BG_PANEL,
            fill_opacity=0.96, stroke_color=accent_color, stroke_width=1.8,
        )

        hdr_bar = RoundedRectangle(
            width=width - 0.18, height=0.38, corner_radius=0.08, fill_color=accent_color,
            fill_opacity=0.16, stroke_color=accent_color, stroke_width=1.0,
        )
        hdr_bar.move_to(bg.get_top() + DOWN * 0.26)

        hdr_txt = Text(header, font=FONT_MONO, font_size=13, weight="BOLD", color=accent_color)
        if hdr_txt.width > width - 0.45:
            hdr_txt.scale_to_fit_width(width - 0.45)
        hdr_txt.move_to(hdr_bar.get_center())

        row_groups.next_to(hdr_bar, DOWN, buff=0.14)
        row_groups.align_to(bg.get_left() + RIGHT * 0.22, LEFT)

        self.bg = bg
        self.hdr = VGroup(hdr_bar, hdr_txt)
        self.rows = row_groups
        self.add(bg, self.hdr, row_groups)


class SegmentCapsule(VGroup):

    def __init__(
        self,
        seg_spec: ElfSegmentSpec,
        source_specs: Sequence[ElfSectionSpec],
        width: float = 3.95,
        height: float = 1.32,
    ) -> None:
        super().__init__()
        self.seg_spec = seg_spec

        outer = RoundedRectangle(
            width=width, height=height, corner_radius=0.04, fill_color=BG_PANEL_ALT,
            fill_opacity=0.95, stroke_color=seg_spec.color, stroke_width=1.8,
        )

        seg_title = Text(
            f"{seg_spec.name}  @{seg_spec.p_vaddr}", font=FONT_MONO, font_size=12, weight="BOLD",
            color=seg_spec.color,
        )
        seg_title.move_to(outer.get_top() + DOWN * 0.20)
        seg_title.align_to(outer.get_left() + RIGHT * 0.14, LEFT)

        raw_perms = "R--" if seg_spec.index == 0 else ("R-X" if seg_spec.index == 1 else "RW-")
        badge = PermissionBadge(raw_perms, scale_factor=0.80)
        badge.move_to(outer.get_top() + DOWN * 0.20)
        badge.align_to(outer.get_right() + LEFT * 0.12, RIGHT)

        chips = VGroup()
        chip_count = max(len(source_specs), 1)
        avail_width = width - 0.28 - (chip_count - 1) * 0.08
        chip_w = avail_width / chip_count

        for src in source_specs:
            chip_rect = RoundedRectangle(
                width=chip_w, height=0.42, corner_radius=0.03, fill_color=src.color,
                fill_opacity=0.14 if not src.is_nobits else 0.08, stroke_color=src.color,
                stroke_width=1.2,
            )
            if src.is_nobits:
                dashed_chip = DashedVMobject(
                    RoundedRectangle(
                        width=chip_w, height=0.42, corner_radius=0.03, stroke_color=COLOR_BSS,
                        stroke_width=1.4,
                    ),
                    num_dashes=16,
                )
                dashed_chip.move_to(chip_rect.get_center())
                chip_rect.set_stroke(opacity=0.0)
                chip_box = VGroup(chip_rect, dashed_chip)
            else:
                chip_box = VGroup(chip_rect)

            short_name = src.name.replace(" (SHT_NOBITS)", "").replace("ELF Header + PHT", "Hdr+PHT")
            c_name = Text(short_name, font=FONT_MONO, font_size=10, weight="BOLD", color=TEXT_PRIMARY)
            c_sub = Text(
                "0B -> 0x580" if src.is_nobits else src.mem_size_label.split(" ")[0],
                font=FONT_MONO, font_size=9,
                color=COLOR_BSS if src.is_nobits else TEXT_SECONDARY,
            )
            c_stack = VGroup(c_name, c_sub).arrange(DOWN, buff=0.025)
            if c_stack.width > chip_w - 0.12:
                c_stack.scale_to_fit_width(chip_w - 0.12)
            c_stack.move_to(chip_rect.get_center())
            chips.add(VGroup(chip_box, c_stack))

        chips.arrange(RIGHT, buff=0.08)
        chips.move_to(outer.get_bottom() + UP * 0.56)

        meta_line = Text(
            f"filesz={seg_spec.p_filesz}  memsz={seg_spec.p_memsz}", font=FONT_MONO,
            font_size=10,
            color=COLOR_BSS if seg_spec.p_memsz != seg_spec.p_filesz else TEXT_SECONDARY,
        )
        meta_line.move_to(outer.get_bottom() + UP * 0.16)

        # выставляем z_index вручную, чтобы чипы секций не перекрывались фоном сегмента
        self.outer = outer.set_z_index(1)
        self.seg_title = seg_title.set_z_index(3)
        self.badge = badge.set_z_index(3)
        self.chips = chips.set_z_index(4)
        self.meta_line = meta_line.set_z_index(3)
        self.add(outer, seg_title, badge, chips, meta_line)


class PhdrDescriptorCard(VGroup):

    def __init__(self, seg_spec: ElfSegmentSpec, width: float = 3.85) -> None:
        super().__init__()
        self.seg_spec = seg_spec
        has_bss_delta = seg_spec.p_filesz != seg_spec.p_memsz

        bg = RoundedRectangle(
            width=width, height=0.96, corner_radius=0.10, fill_color=BG_CARD, fill_opacity=0.94,
            stroke_color=seg_spec.color, stroke_width=1.5,
        )

        hdr = Text(
            f"Elf64_Phdr[{seg_spec.index}]  ({seg_spec.p_type})", font=FONT_MONO, font_size=11,
            weight="BOLD", color=seg_spec.color,
        )
        hdr.move_to(bg.get_top() + DOWN * 0.18)
        hdr.align_to(bg.get_left() + RIGHT * 0.14, LEFT)

        align_tag = Text(f"align={seg_spec.p_align}", font=FONT_MONO, font_size=10, color=TEXT_MUTED)
        align_tag.move_to(bg.get_top() + DOWN * 0.18)
        align_tag.align_to(bg.get_right() + LEFT * 0.14, RIGHT)

        line1 = Text(
            f"p_offset={seg_spec.p_offset} -> p_vaddr={seg_spec.p_vaddr}", font=FONT_MONO,
            font_size=11, color=TEXT_PRIMARY,
        )
        if line1.width > width - 0.28:
            line1.scale_to_fit_width(width - 0.28)
        line1.move_to(bg.get_center() + DOWN * 0.03)
        line1.align_to(bg.get_left() + RIGHT * 0.14, LEFT)

        sz_suffix = "  (+0x580 .bss!)" if has_bss_delta else "  (1:1 copy)"
        line2 = Text(
            f"filesz={seg_spec.p_filesz} | memsz={seg_spec.p_memsz}{sz_suffix}", font=FONT_MONO,
            font_size=10, weight="BOLD" if has_bss_delta else "NORMAL",
            color=COLOR_BSS if has_bss_delta else TEXT_SECONDARY,
        )
        if line2.width > width - 0.28:
            line2.scale_to_fit_width(width - 0.28)
        line2.move_to(bg.get_bottom() + UP * 0.17)
        line2.align_to(bg.get_left() + RIGHT * 0.14, LEFT)

        self.bg = bg
        self.line1 = line1
        self.line2 = line2
        self.add(bg, hdr, align_tag, line1, line2)


class VirtualPageFrame(VGroup):

    def __init__(
        self,
        page_spec: VirtualPageSpec,
        width: float = 3.95,
        height: float = 1.44,
    ) -> None:
        super().__init__()
        self.page_spec = page_spec
        self.frame_w = width
        self.frame_h = height

        frame = RoundedRectangle(
            width=width, height=height, corner_radius=0.10, fill_color=BG_PANEL,
            fill_opacity=0.90, stroke_color=GRID_DOT, stroke_width=1.6,
        )

        addr_top = Text(
            page_spec.vaddr_start, font=FONT_MONO, font_size=11, weight="BOLD",
            color=page_spec.color,
        )
        addr_top.next_to(frame.get_corner(UL), LEFT, buff=0.12)
        addr_top.shift(DOWN * 0.10)

        addr_bot = Text(page_spec.vaddr_end, font=FONT_MONO, font_size=10, color=TEXT_MUTED)
        addr_bot.next_to(frame.get_corner(DOWN + LEFT), LEFT, buff=0.12)
        addr_bot.shift(UP * 0.10)

        tick_top = Line(
            frame.get_corner(UL) + LEFT * 0.07, frame.get_corner(UL),
            stroke_color=page_spec.color, stroke_width=1.5,
        )
        tick_bot = Line(
            frame.get_corner(DOWN + LEFT) + LEFT * 0.07, frame.get_corner(DOWN + LEFT),
            stroke_color=TEXT_MUTED, stroke_width=1.2,
        )

        hdr_h = 0.28
        hdr_line = DashedLine(
            frame.get_top() + DOWN * hdr_h + LEFT * (width / 2 - 0.08),
            frame.get_top() + DOWN * hdr_h + RIGHT * (width / 2 - 0.08), dash_length=0.08,
            stroke_color=GRID_DOT, stroke_width=1.0,
        )
        page_lbl = Text(
            f"Page #{page_spec.page_index} (4 KB = 0x1000)", font=FONT_MONO, font_size=10,
            color=TEXT_SECONDARY,
        )
        page_lbl.move_to(frame.get_top() + DOWN * 0.14)
        page_lbl.align_to(frame.get_left() + RIGHT * 0.12, LEFT)

        perm_badge = PermissionBadge(page_spec.perms, scale_factor=0.76)
        perm_badge.move_to(frame.get_top() + DOWN * 0.14)
        perm_badge.align_to(frame.get_right() + LEFT * 0.10, RIGHT)

        usable_h = height - hdr_h - 0.10
        usable_top_y = frame.get_top()[1] - hdr_h - 0.04
        inner_w = width - 0.20

        file_h = usable_h * page_spec.occupied_ratio
        file_rect = RoundedRectangle(
            width=inner_w, height=max(file_h, 0.24), corner_radius=0.06,
            fill_color=page_spec.color, fill_opacity=0.25, stroke_color=page_spec.color,
            stroke_width=1.6,
        )
        file_rect.move_to([frame.get_center()[0], usable_top_y - file_rect.height / 2, 0])

        file_note = (
            ".data (from disk: p_filesz=0x380)"
            if page_spec.has_bss_expansion
            else page_spec.page_note
        )
        file_txt = Text(file_note, font=FONT_MONO, font_size=10, weight="BOLD", color=TEXT_PRIMARY)
        if file_txt.width > inner_w - 0.20:
            file_txt.scale_to_fit_width(inner_w - 0.20)
        file_txt.move_to(file_rect.get_center())
        mapped_payload = VGroup(file_rect, file_txt)

        bss_payload = VGroup()
        next_top_y = file_rect.get_bottom()[1] - 0.03
        if page_spec.has_bss_expansion:
            bss_h = usable_h * page_spec.bss_ratio
            bss_rect = RoundedRectangle(
                width=inner_w, height=max(bss_h, 0.30), corner_radius=0.06, fill_color=COLOR_BSS,
                fill_opacity=0.24, stroke_color=COLOR_BSS, stroke_width=1.7,
            )
            bss_rect.move_to([frame.get_center()[0], next_top_y - bss_rect.height / 2, 0])
            bss_txt = Text(
                ".bss: 00 00 00 00 (memsz - filesz)", font=FONT_MONO, font_size=10,
                weight="BOLD", color=COLOR_BSS,
            )
            if bss_txt.width > inner_w - 0.20:
                bss_txt.scale_to_fit_width(inner_w - 0.20)
            bss_txt.move_to(bss_rect.get_center())
            bss_payload.add(bss_rect, bss_txt)
            next_top_y = bss_rect.get_bottom()[1] - 0.03

        bottom_limit_y = frame.get_bottom()[1] + 0.05
        pad_h = max(next_top_y - bottom_limit_y, 0.16)
        pad_rect = RoundedRectangle(
            width=inner_w, height=pad_h, corner_radius=0.05, fill_color=COLOR_PADDING,
            fill_opacity=0.55, stroke_color=GRID_DOT, stroke_width=0.9,
        )
        pad_rect.move_to([frame.get_center()[0], next_top_y - pad_h / 2, 0])
        pad_txt = Text("Page Padding (4 KB alignment)", font=FONT_SANS, font_size=9, color=TEXT_MUTED)
        if pad_txt.width > inner_w - 0.22:
            pad_txt.scale_to_fit_width(inner_w - 0.22)
        pad_txt.move_to(pad_rect.get_center())
        padding_zone = VGroup(pad_rect, pad_txt)

        self.frame = frame
        self.addr_labels = VGroup(addr_top, addr_bot, tick_top, tick_bot)
        self.header_group = VGroup(hdr_line, page_lbl, perm_badge)
        self.perm_badge = perm_badge
        self.mapped_payload = mapped_payload.set_z_index(4)
        self.bss_payload = bss_payload.set_z_index(4)
        self.padding_zone = padding_zone.set_z_index(3)
        # запоминаем смещения внутренних слоев, чтобы подвинуть их после размещения колонки
        self._payload_offsets = (
            mapped_payload.get_center() - frame.get_center(),
            bss_payload.get_center() - frame.get_center() if len(bss_payload) > 0 else ORIGIN,
            padding_zone.get_center() - frame.get_center(),
        )

        self.add(frame, self.addr_labels, self.header_group)

    def sync_payload_positions(self) -> None:
        c = self.frame.get_center()
        off_map, off_bss, off_pad = self._payload_offsets
        self.mapped_payload.move_to(c + off_map)
        if len(self.bss_payload) > 0:
            self.bss_payload.move_to(c + off_bss)
        self.padding_zone.move_to(c + off_pad)


class VirtualMemoryStack(VGroup):

    def __init__(self, page_specs: Sequence[VirtualPageSpec], width: float = 3.95) -> None:
        super().__init__()
        self.pages: VGroup = VGroup()
        self.page_list = []

        for p_spec in page_specs:
            page_frame = VirtualPageFrame(p_spec, width=width, height=1.40)
            self.page_list.append(page_frame)
            self.pages.add(page_frame)

        self.pages.arrange(DOWN, buff=0.14)

        header = Text("Process Virtual Memory (VAS)", font=FONT_SANS, font_size=15, weight="BOLD", color=TEXT_PRIMARY)
        sub = Text("MMU Granularity: 4 KB Pages (0x1000)", font=FONT_MONO, font_size=11, color=COLOR_ACCENT)
        title_block = VGroup(header, sub).arrange(DOWN, aligned_edge=LEFT, buff=0.04)
        title_block.next_to(self.pages, UP, buff=0.16)
        title_block.align_to(self.pages.get_right(), RIGHT)

        self.title_block = title_block
        self.add(title_block, self.pages)


class CpuMmuWidget(VGroup):

    def __init__(
        self,
        rip_value: str = "0x000000",
        mmu_status: str = "W^X GUARD: ACTIVE",
        status_color: str = COLOR_SUCCESS,
        width: float = 3.55,
    ) -> None:
        super().__init__()
        bg = RoundedRectangle(
            width=width, height=0.98, corner_radius=0.04, fill_color=BG_PANEL, fill_opacity=0.95,
            stroke_color=status_color, stroke_width=1.5,
        )

        cpu_tag = Text("CPU x86-64 / MMU", font=FONT_MONO, font_size=12, weight="BOLD", color=TEXT_SECONDARY)
        cpu_tag.move_to(bg.get_top() + DOWN * 0.19)
        cpu_tag.align_to(bg.get_left() + RIGHT * 0.16, LEFT)

        rip_row = Text(
            f"RIP = {rip_value}", font=FONT_MONO, font_size=13, weight="BOLD",
            color=COLOR_ACCENT if rip_value != "0x000000" else TEXT_MUTED,
        )
        rip_row.move_to(bg.get_center() + DOWN * 0.02)
        rip_row.align_to(bg.get_left() + RIGHT * 0.16, LEFT)

        mmu_row = Text(mmu_status, font=FONT_MONO, font_size=11, weight="BOLD", color=status_color)
        if mmu_row.width > width - 0.32:
            mmu_row.scale_to_fit_width(width - 0.32)
        mmu_row.move_to(bg.get_bottom() + UP * 0.18)
        mmu_row.align_to(bg.get_left() + RIGHT * 0.16, LEFT)

        self.bg = bg
        self.rip_row = rip_row
        self.mmu_row = mmu_row
        self.add(bg, cpu_tag, rip_row, mmu_row)
