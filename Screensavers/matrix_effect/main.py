"""Screensaver Matrix Rain para Windows 11."""

from __future__ import annotations

import json
import os
import random
import sys
from dataclasses import dataclass
from pathlib import Path

os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")

try:
    ctypes_available = True
    import ctypes
    from ctypes import wintypes
except ImportError:
    ctypes_available = False
    ctypes = None  # type: ignore
    wintypes = None  # type: ignore


APP_NAME = "MatrixRain"
CHARSET = (
    "ｦｧｨｩｪｫｬｭｮｯｰｱｲｳｴｵｶｷｸｹｺｻｼｽｾｿﾀﾁﾂﾃﾄﾅﾆﾇﾈﾉﾊﾋﾌﾍﾎﾏﾐﾑﾒﾓﾔﾕﾖﾗﾘﾙﾚﾛﾜﾝ"
    "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ"
)
THEMES = {
    "verde": ((0, 255, 70), (180, 255, 180)),
    "cian": ((0, 220, 255), (180, 255, 255)),
    "ambar": ((255, 180, 40), (255, 230, 160)),
    "rojo": ((255, 50, 50), (255, 180, 180)),
}


def appdata_dir() -> Path:
    root = Path(os.environ.get("APPDATA", Path.home()))
    path = root / APP_NAME
    path.mkdir(parents=True, exist_ok=True)
    return path


def config_path() -> Path:
    return appdata_dir() / "config.json"


def default_config() -> dict:
    return {
        "theme": "verde",
        "speed": 1.0,
        "density": 1.0,
        "font_size": 18,
        "trail": 40,
    }


def load_config() -> dict:
    cfg = default_config()
    path = config_path()
    if path.exists():
        try:
            loaded = json.loads(path.read_text(encoding="utf-8"))
            if isinstance(loaded, dict):
                cfg.update(loaded)
        except (OSError, json.JSONDecodeError):
            pass
    cfg["theme"] = cfg["theme"] if cfg["theme"] in THEMES else "verde"
    cfg["speed"] = float(min(3.0, max(0.3, cfg["speed"])))
    cfg["density"] = float(min(2.0, max(0.3, cfg["density"])))
    cfg["font_size"] = int(min(36, max(12, cfg["font_size"])))
    cfg["trail"] = int(min(90, max(15, cfg["trail"])))
    return cfg


def save_config(cfg: dict) -> None:
    config_path().write_text(json.dumps(cfg, indent=2), encoding="utf-8")


def is_frozen() -> bool:
    return bool(getattr(sys, "frozen", False))


def enable_dpi_awareness() -> None:
    if not ctypes_available or os.name != "nt":
        return
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(2)
    except Exception:
        try:
            ctypes.windll.user32.SetProcessDPIAware()
        except Exception:
            pass


@dataclass
class LaunchMode:
    kind: str  # screensaver | preview | config | window
    hwnd: int | None = None


def _parse_hwnd(value: str) -> int | None:
    value = value.strip()
    try:
        if value.lower().startswith("0x"):
            return int(value, 16)
        return int(value)
    except ValueError:
        return None


def parse_launch_mode(argv: list[str]) -> LaunchMode:
    if not argv:
        return LaunchMode("screensaver" if is_frozen() else "window")

    i = 0
    while i < len(argv):
        raw = argv[i]
        token = raw.lower()
        if token in ("/s", "-s", "--screensaver"):
            return LaunchMode("screensaver")
        if token in ("/c", "-c", "--config") or token.startswith("/c:") or token.startswith("-c:"):
            return LaunchMode("config")
        if token in ("/p", "-p", "--preview") or token.startswith("/p:") or token.startswith("-p:"):
            hwnd = None
            if ":" in raw:
                hwnd = _parse_hwnd(raw.split(":", 1)[1])
            elif i + 1 < len(argv):
                hwnd = _parse_hwnd(argv[i + 1])
            return LaunchMode("preview", hwnd)
        if token in ("/w", "-w", "--window"):
            return LaunchMode("window")
        i += 1
    return LaunchMode("screensaver" if is_frozen() else "window")


def show_config_dialog() -> None:
    import tkinter as tk
    from tkinter import ttk

    cfg = load_config()
    root = tk.Tk()
    root.title("Matrix Rain — Configuración")
    root.resizable(False, False)
    root.attributes("-topmost", True)

    theme = tk.StringVar(value=cfg["theme"])
    speed = tk.DoubleVar(value=cfg["speed"])
    density = tk.DoubleVar(value=cfg["density"])
    font_size = tk.IntVar(value=cfg["font_size"])
    trail = tk.IntVar(value=cfg["trail"])

    pad = {"padx": 12, "pady": 6}
    frame = ttk.Frame(root, padding=16)
    frame.grid(row=0, column=0)

    ttk.Label(frame, text="Color").grid(row=0, column=0, sticky="w", **pad)
    ttk.Combobox(
        frame,
        textvariable=theme,
        values=list(THEMES.keys()),
        state="readonly",
        width=18,
    ).grid(row=0, column=1, **pad)

    def labeled_scale(row: int, text: str, var: tk.Variable, frm: float, to: float) -> None:
        ttk.Label(frame, text=text).grid(row=row, column=0, sticky="w", **pad)
        ttk.Scale(frame, variable=var, from_=frm, to=to, length=180).grid(row=row, column=1, **pad)

    labeled_scale(1, "Velocidad", speed, 0.3, 3.0)
    labeled_scale(2, "Densidad", density, 0.3, 2.0)
    labeled_scale(3, "Tamaño", font_size, 12, 36)
    labeled_scale(4, "Estela", trail, 15, 90)

    def on_ok() -> None:
        save_config(
            {
                "theme": theme.get(),
                "speed": round(float(speed.get()), 2),
                "density": round(float(density.get()), 2),
                "font_size": int(font_size.get()),
                "trail": int(trail.get()),
            }
        )
        root.destroy()

    buttons = ttk.Frame(frame)
    buttons.grid(row=5, column=0, columnspan=2, pady=(10, 0))
    ttk.Button(buttons, text="Guardar", command=on_ok).grid(row=0, column=0, padx=6)
    ttk.Button(buttons, text="Cancelar", command=root.destroy).grid(row=0, column=1, padx=6)

    root.eval("tk::PlaceWindow . center")
    root.mainloop()


def load_font(pygame, size: int):
    candidates = ("MS Gothic", "Yu Gothic", "Malgun Gothic", "Consolas", "Courier New")
    for name in candidates:
        try:
            font = pygame.font.SysFont(name, size, bold=True)
            if font:
                return font
        except Exception:
            continue
    return pygame.font.Font(None, size)


class GlyphCache:
    def __init__(self, pygame, font) -> None:
        self.pygame = pygame
        self.font = font
        self.cache: dict[tuple[str, tuple[int, int, int]], object] = {}

    def get(self, char: str, color: tuple[int, int, int]):
        key = (char, color)
        glyph = self.cache.get(key)
        if glyph is None:
            glyph = self.font.render(char, True, color)
            self.cache[key] = glyph
        return glyph


@dataclass
class Stream:
    x: int
    y: float
    speed: float
    length: int
    chars: list[str]


def random_char() -> str:
    return random.choice(CHARSET)


def make_streams(width: int, height: int, font_size: int, density: float) -> list[Stream]:
    cols = max(8, int((width / font_size) * density))
    streams: list[Stream] = []
    for i in range(cols):
        length = random.randint(8, 28)
        streams.append(
            Stream(
                x=i * (width / cols),
                y=random.uniform(-height, height),
                speed=random.uniform(0.35, 1.25),
                length=length,
                chars=[random_char() for _ in range(length)],
            )
        )
    return streams


def shade(color: tuple[int, int, int], factor: float) -> tuple[int, int, int]:
    factor = max(0.0, min(1.0, factor))
    return (
        int(color[0] * factor),
        int(color[1] * factor),
        int(color[2] * factor),
    )


def parent_window_alive(hwnd: int | None) -> bool:
    if not hwnd or not ctypes_available or os.name != "nt":
        return True
    try:
        return bool(ctypes.windll.user32.IsWindow(hwnd))
    except Exception:
        return True


def client_size(hwnd: int) -> tuple[int, int]:
    rect = wintypes.RECT()
    ctypes.windll.user32.GetClientRect(hwnd, ctypes.byref(rect))
    w = max(16, rect.right - rect.left)
    h = max(16, rect.bottom - rect.top)
    return w, h


def run_matrix(mode: LaunchMode) -> None:
    import pygame

    cfg = load_config()
    theme_body, theme_head = THEMES[cfg["theme"]]
    font_size = cfg["font_size"]
    if mode.kind == "preview":
        font_size = max(10, font_size // 2)

    if mode.kind == "preview" and mode.hwnd and os.name == "nt":
        os.environ["SDL_WINDOWID"] = str(mode.hwnd)
        os.environ["SDL_VIDEODRIVER"] = "windows"

    pygame.init()
    pygame.display.set_caption("Matrix Rain")

    flags = 0
    if mode.kind == "screensaver":
        screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
        pygame.mouse.set_visible(False)
    elif mode.kind == "preview" and mode.hwnd:
        w, h = client_size(mode.hwnd)
        screen = pygame.display.set_mode((w, h))
    else:
        screen = pygame.display.set_mode((960, 540), flags)
        pygame.mouse.set_visible(True)

    width, height = screen.get_size()
    clock = pygame.time.Clock()
    font = load_font(pygame, font_size)
    glyphs = GlyphCache(pygame, font)
    streams = make_streams(width, height, font_size, cfg["density"])

    fade = pygame.Surface((width, height))
    fade.fill((0, 0, 0))
    fade.set_alpha(int(cfg["trail"]))

    start_mouse = pygame.mouse.get_pos()
    running = True

    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif mode.kind != "preview" and event.type in (pygame.KEYDOWN, pygame.MOUSEBUTTONDOWN):
                running = False
            elif mode.kind == "screensaver" and event.type == pygame.MOUSEMOTION:
                mx, my = event.pos
                if abs(mx - start_mouse[0]) + abs(my - start_mouse[1]) > 12:
                    running = False

        if mode.kind == "preview" and not parent_window_alive(mode.hwnd):
            running = False
            break

        screen.blit(fade, (0, 0))

        for stream in streams:
            stream.y += stream.speed * 18 * cfg["speed"]
            if random.random() < 0.08:
                idx = random.randrange(len(stream.chars))
                stream.chars[idx] = random_char()

            if stream.y - stream.length * font_size > height:
                stream.y = random.uniform(-height * 0.4, 0)
                stream.speed = random.uniform(0.35, 1.25)
                stream.length = random.randint(8, 28)
                stream.chars = [random_char() for _ in range(stream.length)]

            for i, char in enumerate(stream.chars):
                gy = stream.y - i * font_size
                if gy < -font_size or gy > height:
                    continue
                if i == 0:
                    color = theme_head
                else:
                    fade_factor = max(0.12, 1.0 - (i / max(1, stream.length)))
                    color = shade(theme_body, fade_factor)
                screen.blit(glyphs.get(char, color), (int(stream.x), int(gy)))

        pygame.display.flip()
        clock.tick(60)

    pygame.quit()


def main() -> int:
    enable_dpi_awareness()
    mode = parse_launch_mode(sys.argv[1:])
    if mode.kind == "config":
        show_config_dialog()
        return 0
    run_matrix(mode)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
