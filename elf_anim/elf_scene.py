from manim import (
    DOWN,
    LEFT,
    RIGHT,
    UP,
    Create,
    CurvedArrow,
    FadeIn,
    FadeOut,
    Indicate,
    LaggedStart,
    Line,
    Rectangle,
    Scene,
    Text,
    TransformFromCopy,
    VGroup,
    Write,
)

from .memory_blocks import (
    make_address_ruler,
    make_bss_zero_line,
    make_dimension_bracket,
    make_mapping_ribbon,
    make_page_permission_tag,
    make_section_block,
    make_segment_bracket,
    make_wavy_top,
    make_zero_grid,
)
from .theme import (
    COL_BSS,
    COL_DATA,
    COL_HEADER,
    COL_IGNORED,
    COL_INIT,
    COL_RODATA,
    COL_SEG_R,
    COL_SEG_RW,
    COL_SEG_RX,
    COL_TEXT,
    DISK_WIDTH,
    DISK_X_LEFT,
    DISK_X_RIGHT,
    FONT_MAIN,
    FONT_SANS,
    TAPE_BG,
    TAPE_BOT_Y,
    TAPE_TOP_Y,
    TEXT_DIM,
    TEXT_MUTED,
    VM_WIDTH,
    VM_X_LEFT,
    VM_X_RIGHT,
    WHITE,
)


def run_elf_deployment(scene: Scene) -> None:
    # ------------------------------------------------------------------
    # 1. Заголовок и каркасы двух лент памяти (На диске / Виртуальная память)
    # ------------------------------------------------------------------
    title = Text(
        "ELF-файл: из диска в виртуальную память",
        font=FONT_MAIN,
        font_size=28,
        weight="BOLD",
        color=WHITE,
    )
    title.move_to([0.0, 3.55, 0.0])

    disk_hdr = Text("На диске (секции)", font=FONT_SANS, font_size=20, color=WHITE)
    disk_hdr.move_to([DISK_X_LEFT + DISK_WIDTH / 2, 2.98, 0.0])

    vm_hdr = Text("Виртуальная память (сегменты)", font=FONT_SANS, font_size=20, color=WHITE)
    vm_hdr.move_to([VM_X_LEFT + VM_WIDTH / 2, 2.98, 0.0])

    scene.play(Write(title), run_time=1.1)
    scene.play(FadeIn(disk_hdr), FadeIn(vm_hdr), run_time=0.7)

    # геометрия секций на диске (сверху вниз от TAPE_TOP_Y = 2.45)
    y0 = TAPE_TOP_Y  # 2.45 (0x0000)
    h_ehdr, p_ehdr = 0.48, 0.16
    y_ro = y0 - h_ehdr - p_ehdr  # 1.81 (0x0400)
    h_ro, p_ro = 0.44, 0.16
    y_init = y_ro - h_ro - p_ro  # 1.21 (0x0800)
    h_init = 0.28
    y_text = y_init - h_init  # 0.93
    h_text, p_text = 0.86, 0.16
    y_data = y_text - h_text - p_text  # -0.09 (0x1400)
    h_data = 0.50
    y_bss_disk = y_data - h_data  # -0.59 (тонкая линия .bss = 0 байт)
    p_data = 0.18
    y_sym = y_bss_disk - p_data  # -0.77 (0x1800)
    h_sym = 0.52
    y_sht = y_sym - h_sym  # -1.29 (0x1C00)
    h_sht = 0.52
    y_disk_end = y_sht - h_sht  # -1.81 (0x2000)

    disk_h = y0 - y_disk_end
    disk_shell = Rectangle(
        width=DISK_WIDTH,
        height=disk_h,
        fill_color=TAPE_BG,
        fill_opacity=0.85,
        stroke_color=WHITE,
        stroke_width=2.2,
    )
    disk_shell.move_to([DISK_X_LEFT + DISK_WIDTH / 2, (y0 + y_disk_end) / 2, 0.0])

    disk_rulers = VGroup(
        make_address_ruler(DISK_X_LEFT, DISK_X_RIGHT, y0, "0x0000", side="left", draw_inner_line=False),
        make_address_ruler(DISK_X_LEFT, DISK_X_RIGHT, y_ro, "0x0400", side="left"),
        make_address_ruler(DISK_X_LEFT, DISK_X_RIGHT, y_init, "0x0800", side="left"),
        make_address_ruler(DISK_X_LEFT, DISK_X_RIGHT, y_data, "0x1400", side="left"),
        make_address_ruler(DISK_X_LEFT, DISK_X_RIGHT, y_sym, "0x1800", side="left"),
        make_address_ruler(DISK_X_LEFT, DISK_X_RIGHT, y_disk_end, "0x2000", side="left", draw_inner_line=False),
    )

    # геометрия 3 страниц по 4 КБ (0x1000) в виртуальной памяти
    page_h = 1.90
    vm_y0 = TAPE_TOP_Y  # 2.45 (0x400000)
    vm_y1 = vm_y0 - page_h  # 0.55 (0x401000)
    vm_y2 = vm_y1 - page_h  # -1.35 (0x402000)
    vm_y3 = vm_y2 - page_h  # -3.25 (0x403000)

    vm_shell = Rectangle(
        width=VM_WIDTH,
        height=page_h * 3,
        fill_color=TAPE_BG,
        fill_opacity=0.80,
        stroke_color=WHITE,
        stroke_width=2.2,
    )
    vm_shell.move_to([VM_X_LEFT + VM_WIDTH / 2, (vm_y0 + vm_y3) / 2, 0.0])
    vm_wave = make_wavy_top(VM_X_LEFT, VM_WIDTH, vm_y0)

    vm_rulers = VGroup(
        make_address_ruler(VM_X_LEFT, VM_X_RIGHT, vm_y0, "0x400000", side="right", draw_inner_line=False),
        make_address_ruler(VM_X_LEFT, VM_X_RIGHT, vm_y1, "0x401000", side="right"),
        make_address_ruler(VM_X_LEFT, VM_X_RIGHT, vm_y2, "0x402000", side="right"),
        make_address_ruler(VM_X_LEFT, VM_X_RIGHT, vm_y3, "0x403000", side="right", draw_inner_line=False),
    )

    scene.play(
        Create(disk_shell),
        Create(disk_rulers),
        Create(vm_shell),
        Create(vm_wave),
        Create(vm_rulers),
        run_time=1.3,
    )

    # ------------------------------------------------------------------
    # 2. Наполнение файла на диске исходными секциями
    # ------------------------------------------------------------------
    d_ehdr = make_section_block(DISK_X_LEFT, y0, DISK_WIDTH, h_ehdr, COL_HEADER, "ELF Header + PHT", font_size=14)
    d_ehdr_pad = make_zero_grid(DISK_X_LEFT, y0 - h_ehdr, DISK_WIDTH, p_ehdr)

    d_ro = make_section_block(DISK_X_LEFT, y_ro, DISK_WIDTH, h_ro, COL_RODATA, ".rodata", font_size=16)
    d_ro_pad = make_zero_grid(DISK_X_LEFT, y_ro - h_ro, DISK_WIDTH, p_ro)

    d_init = make_section_block(DISK_X_LEFT, y_init, DISK_WIDTH, h_init, COL_INIT, ".init", font_size=14)
    d_text = make_section_block(DISK_X_LEFT, y_text, DISK_WIDTH, h_text, COL_TEXT, ".text", font_size=18)
    d_text_pad = make_zero_grid(DISK_X_LEFT, y_text - h_text, DISK_WIDTH, p_text)

    d_data = make_section_block(DISK_X_LEFT, y_data, DISK_WIDTH, h_data, COL_DATA, ".data", font_size=17)
    d_bss_line = make_bss_zero_line(DISK_X_LEFT, DISK_WIDTH, y_bss_disk)
    d_data_pad = make_zero_grid(DISK_X_LEFT, y_bss_disk, DISK_WIDTH, p_data)

    d_sym = make_section_block(DISK_X_LEFT, y_sym, DISK_WIDTH, h_sym, COL_IGNORED, ".symtab", text_color=TEXT_DIM, font_size=15)
    d_sht = make_section_block(DISK_X_LEFT, y_sht, DISK_WIDTH, h_sht, COL_IGNORED, "SHT (таблица секций)", text_color=TEXT_DIM, font_size=13)

    disk_items = [
        VGroup(d_ehdr, d_ehdr_pad),
        VGroup(d_ro, d_ro_pad),
        d_init,
        VGroup(d_text, d_text_pad),
        VGroup(d_data, d_data_pad),
        d_bss_line,
        d_sym,
        d_sht,
    ]
    scene.play(LaggedStart(*[FadeIn(item) for item in disk_items], lag_ratio=0.18), run_time=2.6)
    scene.wait(1.2)

    # ------------------------------------------------------------------
    # 3. Превращение секций в сегменты PT_LOAD (группировка по правам)
    # ------------------------------------------------------------------
    seg_hdr = Text("Секции -> Сегменты", font=FONT_SANS, font_size=15, weight="BOLD", color=WHITE)
    seg_hdr.move_to([(DISK_X_RIGHT + VM_X_LEFT) / 2, 2.66, 0.0])

    br_0 = make_segment_bracket(DISK_X_RIGHT, y0, y_ro - h_ro, COL_SEG_R, "PT_LOAD #0", "R")
    br_1 = make_segment_bracket(DISK_X_RIGHT, y_init, y_text - h_text, COL_SEG_RX, "PT_LOAD #1", "R X")
    br_2 = make_segment_bracket(DISK_X_RIGHT, y_data, y_bss_disk - 0.04, COL_SEG_RW, "PT_LOAD #2", "R W")

    skip_label = Text(".symtab и SHT остаются на диске", font=FONT_SANS, font_size=13, color=TEXT_MUTED)
    skip_label.move_to([DISK_X_LEFT + DISK_WIDTH / 2, y_disk_end - 0.34, 0.0])

    scene.play(FadeIn(seg_hdr), run_time=0.5)

    # по очереди выделяем каждую группу секций и показываем образовавшийся сегмент
    scene.play(Create(br_0), Indicate(VGroup(d_ehdr, d_ro), color=COL_SEG_R, scale_factor=1.03), run_time=1.2)
    scene.wait(0.7)

    scene.play(Create(br_1), Indicate(VGroup(d_init, d_text), color=COL_SEG_RX, scale_factor=1.03), run_time=1.2)
    scene.wait(0.7)

    scene.play(Create(br_2), Indicate(VGroup(d_data, d_bss_line[0]), color=COL_SEG_RW, scale_factor=1.03), run_time=1.2)
    scene.wait(0.7)

    # отладочные секции и таблица SHT остаются на диске
    scene.play(
        d_sym.animate.set_opacity(0.32),
        d_sht.animate.set_opacity(0.32),
        FadeIn(skip_label),
        run_time=0.9,
    )
    scene.wait(1.1)

    # убираем промежуточные скобки, освобождая место для цветных лент-трапеций
    scene.play(FadeOut(VGroup(br_0, br_1, br_2, seg_hdr)), run_time=0.6)

    # ------------------------------------------------------------------
    # 4. Развёртывание сегментов в виртуальную память (ленты + нули 0x1000)
    # ------------------------------------------------------------------
    # --- Сегмент PT_LOAD #0 [R] -> страница 0x400000 ---
    v_ehdr = make_section_block(VM_X_LEFT, vm_y0, VM_WIDTH, h_ehdr, COL_HEADER, "ELF Header + PHT", font_size=14)
    v_ro = make_section_block(VM_X_LEFT, vm_y0 - h_ehdr, VM_WIDTH, h_ro, COL_RODATA, ".rodata", font_size=16)
    v_p0_pad_h = page_h - h_ehdr - h_ro
    v_p0_pad = make_zero_grid(VM_X_LEFT, vm_y0 - h_ehdr - h_ro, VM_WIDTH, v_p0_pad_h)

    rib_ehdr = make_mapping_ribbon(DISK_X_RIGHT, y0, y0 - h_ehdr, VM_X_LEFT, vm_y0, vm_y0 - h_ehdr, COL_HEADER)
    rib_ro = make_mapping_ribbon(DISK_X_RIGHT, y_ro, y_ro - h_ro, VM_X_LEFT, vm_y0 - h_ehdr, vm_y0 - h_ehdr - h_ro, COL_RODATA)
    tag_p0 = make_page_permission_tag(VM_X_RIGHT + 0.14, (vm_y0 + vm_y1) / 2, "PT_LOAD #0", "R", COL_SEG_R)

    scene.play(
        FadeIn(rib_ehdr),
        FadeIn(rib_ro),
        TransformFromCopy(d_ehdr, v_ehdr),
        TransformFromCopy(d_ro, v_ro),
        run_time=1.5,
    )
    scene.play(FadeIn(v_p0_pad), FadeIn(tag_p0), run_time=0.9)
    scene.wait(0.8)

    # --- Сегмент PT_LOAD #1 [R X] -> страница 0x401000 ---
    v_init = make_section_block(VM_X_LEFT, vm_y1, VM_WIDTH, h_init, COL_INIT, ".init", font_size=14)
    v_text = make_section_block(VM_X_LEFT, vm_y1 - h_init, VM_WIDTH, h_text, COL_TEXT, ".text", font_size=18)
    v_p1_pad_h = page_h - h_init - h_text
    v_p1_pad = make_zero_grid(VM_X_LEFT, vm_y1 - h_init - h_text, VM_WIDTH, v_p1_pad_h)

    rib_init = make_mapping_ribbon(DISK_X_RIGHT, y_init, y_init - h_init, VM_X_LEFT, vm_y1, vm_y1 - h_init, COL_INIT)
    rib_text = make_mapping_ribbon(DISK_X_RIGHT, y_text, y_text - h_text, VM_X_LEFT, vm_y1 - h_init, vm_y1 - h_init - h_text, COL_TEXT)
    tag_p1 = make_page_permission_tag(VM_X_RIGHT + 0.14, (vm_y1 + vm_y2) / 2, "PT_LOAD #1", "R X", COL_SEG_RX)

    scene.play(
        FadeIn(rib_init),
        FadeIn(rib_text),
        TransformFromCopy(d_init, v_init),
        TransformFromCopy(d_text, v_text),
        run_time=1.5,
    )
    scene.play(FadeIn(v_p1_pad), FadeIn(tag_p1), run_time=0.9)
    scene.wait(0.8)

    # --- Сегмент PT_LOAD #2 [R W] -> страница 0x402000 (.data + рост .bss нулями) ---
    v_data = make_section_block(VM_X_LEFT, vm_y2, VM_WIDTH, h_data, COL_DATA, ".data", font_size=17)
    rib_data = make_mapping_ribbon(DISK_X_RIGHT, y_data, y_data - h_data, VM_X_LEFT, vm_y2, vm_y2 - h_data, COL_DATA)
    tag_p2 = make_page_permission_tag(VM_X_RIGHT + 0.14, (vm_y2 + vm_y3) / 2, "PT_LOAD #2", "R W", COL_SEG_RW)

    scene.play(
        FadeIn(rib_data),
        TransformFromCopy(d_data, v_data),
        FadeIn(tag_p2),
        run_time=1.4,
    )
    scene.wait(0.6)

    # ключевой момент ELF: из тонкой 0-байтовой линии .bss на диске вырастает блок нулей в памяти
    h_bss_vm = 0.78
    v_bss_top = vm_y2 - h_data
    v_bss = make_zero_grid(
        VM_X_LEFT,
        v_bss_top,
        VM_WIDTH,
        h_bss_vm,
        zero_color=COL_BSS,
        bg_color="#2A243A",
        border_color=COL_BSS,
        overlay_label=".bss (0x00)",
    )
    rib_bss = make_mapping_ribbon(
        DISK_X_RIGHT,
        y_bss_disk + 0.02,
        y_bss_disk - 0.02,
        VM_X_LEFT,
        v_bss_top,
        v_bss_top - h_bss_vm,
        COL_BSS,
        opacity=0.38,
    )
    v_p2_pad_h = page_h - h_data - h_bss_vm
    v_p2_pad = make_zero_grid(VM_X_LEFT, v_bss_top - h_bss_vm, VM_WIDTH, v_p2_pad_h)

    scene.play(
        Indicate(d_bss_line, color=COL_BSS, scale_factor=1.08),
        FadeIn(rib_bss),
        FadeIn(v_bss, shift=DOWN * 0.15),
        run_time=1.6,
    )
    scene.play(FadeIn(v_p2_pad), run_time=0.8)
    scene.wait(0.8)

    # ------------------------------------------------------------------
    # 5. Красная размерная стрелка 0x1000 (4 КБ) и точка входа e_entry
    # ------------------------------------------------------------------
    dim_page = make_dimension_bracket(VM_X_RIGHT, vm_y1, vm_y2, "0x1000", "(4 КБ)", side="right")

    entry_arrow = CurvedArrow(
        [VM_X_LEFT + 0.12, vm_y0 - h_ehdr / 2, 0.0],
        [VM_X_LEFT + 0.12, vm_y1 - h_init - h_text / 2, 0.0],
        angle=0.55,
        stroke_color=WHITE,
        stroke_width=2.4,
        tip_length=0.16,
    )
    entry_lbl = Text("e_entry", font=FONT_MAIN, font_size=13, weight="BOLD", color=WHITE)
    entry_lbl.next_to(entry_arrow, LEFT, buff=0.06)

    scene.play(Create(dim_page), run_time=1.1)
    scene.wait(0.8)
    scene.play(Create(entry_arrow), FadeIn(entry_lbl), Indicate(v_text, color=WHITE, scale_factor=1.03), run_time=1.1)
    scene.wait(3.2)
