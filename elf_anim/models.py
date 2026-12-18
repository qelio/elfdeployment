from dataclasses import dataclass
from typing import Sequence, Tuple

from .theme import (
    COLOR_BSS, COLOR_CODE, COLOR_DATA, COLOR_HEADER, COLOR_NON_ALLOC, COLOR_RODATA, COLOR_SEG_RO,
    COLOR_SEG_RW, COLOR_SEG_RX,
)


@dataclass(frozen=True)
class ElfSectionSpec:

    key: str
    name: str
    role: str
    file_offset: str
    file_size_label: str
    mem_size_label: str
    flags_label: str
    perms: str
    shf_alloc: bool
    is_nobits: bool
    visual_height: float
    color: str
    target_segment: int
    hex_preview: str


@dataclass(frozen=True)
class ElfSegmentSpec:

    index: int
    name: str
    p_type: str
    p_flags: str
    p_offset: str
    p_vaddr: str
    p_filesz: str
    p_memsz: str
    p_align: str
    color: str
    source_keys: Tuple[str, ...]
    summary: str


@dataclass(frozen=True)
class VirtualPageSpec:

    page_index: int
    vaddr_start: str
    vaddr_end: str
    perms: str
    segment_index: int
    color: str
    occupied_ratio: float
    has_bss_expansion: bool
    bss_ratio: float
    page_note: str


ELF_ENTRY_POINT = "0x401040"
ELF_MAGIC_BYTES = "7F 45 4C 46  02 01 01 00"
PAGE_SIZE_HEX = "0x1000 (4096 B)"


DISK_SECTIONS: Sequence[ElfSectionSpec] = (
    ElfSectionSpec(
        key="ehdr_pht", name="ELF Header + PHT", role="Boot metadata & segment table",
        file_offset="0x0000", file_size_label="0x0150 (336 B)", mem_size_label="0x0150",
        flags_label="MAPPED", perms="R--", shf_alloc=True, is_nobits=False, visual_height=0.50,
        color=COLOR_HEADER, target_segment=0,
        hex_preview="7F 45 4C 46 | e_phoff=0x40 | e_entry=0x401040",
    ),
    ElfSectionSpec(
        key="rodata", name=".rodata", role="String literals and constants",
        file_offset="0x0150", file_size_label="0x02B0 (688 B)", mem_size_label="0x02B0",
        flags_label="SHF_ALLOC", perms="R--", shf_alloc=True, is_nobits=False,
        visual_height=0.44, color=COLOR_RODATA, target_segment=0,
        hex_preview='48 65 6C 6C 6F 2C 20 45 4C 46 21 00 ("Hello, ELF!")',
    ),
    ElfSectionSpec(
        key="eh_frame", name=".eh_frame", role="Stack unwind metadata",
        file_offset="0x0400", file_size_label="0x0240 (576 B)", mem_size_label="0x0240",
        flags_label="SHF_ALLOC", perms="R--", shf_alloc=True, is_nobits=False,
        visual_height=0.40, color=COLOR_RODATA, target_segment=0,
        hex_preview="14 00 00 00 00 00 00 00 01 7A 52 00",
    ),
    ElfSectionSpec(
        key="init", name=".init + .plt", role="Startup prologue and trampolines",
        file_offset="0x1000", file_size_label="0x0040 (64 B)", mem_size_label="0x0040",
        flags_label="ALLOC | EXEC", perms="R-X", shf_alloc=True, is_nobits=False,
        visual_height=0.40, color=COLOR_CODE, target_segment=1,
        hex_preview="F3 0F 1E FA 48 83 EC 08 48 8B 05 ...",
    ),
    ElfSectionSpec(
        key="text", name=".text", role="Executable machine code (main, _start)",
        file_offset="0x1040", file_size_label="0x06C0 (1728 B)", mem_size_label="0x06C0",
        flags_label="ALLOC | EXEC", perms="R-X", shf_alloc=True, is_nobits=False,
        visual_height=0.58, color=COLOR_CODE, target_segment=1,
        hex_preview="55 48 89 E5 48 8D 3D ... E8 00 00 00 00 C3",
    ),
    ElfSectionSpec(
        key="data", name=".data", role="Initialized global variables",
        file_offset="0x2000", file_size_label="0x0380 (896 B)", mem_size_label="0x0380",
        flags_label="ALLOC | WRITE", perms="RW-", shf_alloc=True, is_nobits=False,
        visual_height=0.46, color=COLOR_DATA, target_segment=2,
        hex_preview="2A 00 00 00  EF BE AD DE  01 00 00 00",
    ),
    ElfSectionSpec(
        key="bss", name=".bss (SHT_NOBITS)",
        role="Uninitialized globals (0 bytes on disk)", file_offset="0x2380",
        file_size_label="0x0000 (0 B!)", mem_size_label="0x0580 (1408 B)",
        flags_label="ALLOC | WRITE | NOBITS", perms="RW-", shf_alloc=True, is_nobits=True,
        visual_height=0.32, color=COLOR_BSS, target_segment=2,
        hex_preview="No bytes on disk -> zero-filled in RAM",
    ),
    ElfSectionSpec(
        key="symtab", name=".symtab + .strtab", role="Debug symbols (not loaded into RAM)",
        file_offset="0x2380", file_size_label="0x0500 (1280 B)", mem_size_label="0x0000",
        flags_label="NO SHF_ALLOC", perms="---", shf_alloc=False, is_nobits=False,
        visual_height=0.38, color=COLOR_NON_ALLOC, target_segment=-1,
        hex_preview="main\0_start\0global_counter\0",
    ),
    ElfSectionSpec(
        key="sht", name="Section Header Table (SHT)", role="Section table for linker & gdb",
        file_offset="0x2880", file_size_label="0x0440 (1088 B)", mem_size_label="0x0000",
        flags_label="LINKER VIEW ONLY", perms="---", shf_alloc=False, is_nobits=False,
        visual_height=0.38, color=COLOR_NON_ALLOC, target_segment=-1,
        hex_preview="Elf64_Shdr[0..16] (ignored by OS kernel)",
    ),
)


PT_LOAD_SEGMENTS: Sequence[ElfSegmentSpec] = (
    ElfSegmentSpec(
        index=0, name="PT_LOAD #0", p_type="PT_LOAD", p_flags="PF_R (R--)", p_offset="0x0000",
        p_vaddr="0x400000", p_filesz="0x0640", p_memsz="0x0640", p_align="0x1000",
        color=COLOR_SEG_RO, source_keys=("ehdr_pht", "rodata", "eh_frame"),
        summary="Headers + constants (.rodata, .eh_frame)",
    ),
    ElfSegmentSpec(
        index=1, name="PT_LOAD #1", p_type="PT_LOAD", p_flags="PF_R | PF_X (R-X)",
        p_offset="0x1000", p_vaddr="0x401000", p_filesz="0x0700", p_memsz="0x0700",
        p_align="0x1000", color=COLOR_SEG_RX, source_keys=("init", "text"),
        summary="Executable code (.init, .plt, .text)",
    ),
    ElfSegmentSpec(
        index=2, name="PT_LOAD #2", p_type="PT_LOAD", p_flags="PF_R | PF_W (RW-)",
        p_offset="0x2000", p_vaddr="0x402000", p_filesz="0x0380", p_memsz="0x0900",
        p_align="0x1000", color=COLOR_SEG_RW, source_keys=("data", "bss"),
        summary="Writable data (.data from disk + .bss zeros)",
    ),
)


VIRTUAL_PAGES: Sequence[VirtualPageSpec] = (
    VirtualPageSpec(
        page_index=0, vaddr_start="0x400000", vaddr_end="0x400FFF", perms="R--", segment_index=0,
        color=COLOR_SEG_RO, occupied_ratio=0.62, has_bss_expansion=False, bss_ratio=0.0,
        page_note="ELF Hdr + PHT + .rodata + .eh_frame",
    ),
    VirtualPageSpec(
        page_index=1, vaddr_start="0x401000", vaddr_end="0x401FFF", perms="R-X", segment_index=1,
        color=COLOR_SEG_RX, occupied_ratio=0.68, has_bss_expansion=False, bss_ratio=0.0,
        page_note=".init + .plt + .text  [e_entry = 0x401040]",
    ),
    VirtualPageSpec(
        page_index=2, vaddr_start="0x402000", vaddr_end="0x402FFF", perms="RW-", segment_index=2,
        color=COLOR_SEG_RW, occupied_ratio=0.34, has_bss_expansion=True, bss_ratio=0.42,
        page_note=".data (p_filesz) + .bss (0x00 to p_memsz)",
    ),
)
