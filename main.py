from manim import Scene, config

from elf_anim.elf_scene import run_elf_deployment
from elf_anim.theme import BG_COLOR

config.background_color = BG_COLOR


class ELFDeploymentScene(Scene):
    def construct(self) -> None:
        run_elf_deployment(self)
