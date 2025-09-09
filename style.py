from pathlib import Path
import pygame


def init_style(screen_size):
    w, h = screen_size
    base_scale = min(w / 1920.0, h / 1080.0)
    return {
        "W": w,
        "H": h,
        "SCALE": base_scale,

        # i3Works palette / typography vibe
        "BG": pygame.Color("#0A1633"),
        "FG": pygame.Color("#FFFFFF"),
        "ACCENT": pygame.Color("#2F80ED"),
        "ACCENT2": pygame.Color("#00ADEF"),

        "BTN_BG": pygame.Color("#FFFFFF"),        # White background
        "BTN_BORDER": pygame.Color("#2F80ED"),    # Blue border
        "BTN_FG": pygame.Color("#2F80ED"),        # Blue text

        "INPUT_BG": pygame.Color("#FFFFFF"),
        "INPUT_BORDER": pygame.Color("#2F80ED"),
        "INPUT_FG": pygame.Color("#2F80ED"),  # blue text inside inputs
        "INPUT_PH": pygame.Color(150, 150, 150),  # placeholder grey
        "CARET_MS": 550,  # blink every ~0.55s

        "RADIUS": int(12 * base_scale),
        "GAP": int(20 * base_scale),
        "PADDING": int(18 * base_scale),

        "FS_XL": int(72 * base_scale),
        "FS_LG": int(40 * base_scale),
        "FS_MD": int(28 * base_scale),
        "FS_SM": int(22 * base_scale),
    }


def load_fonts(style, asset_dir: Path):
    """
    Prefer Barlow (Barlow-Regular.ttf / Barlow-Bold.ttf) if present.
    Fallback to Inter if present. Otherwise use system fonts.
    """
    try:
        barlow_regular = asset_dir / "fonts" / "Barlow-Regular.ttf"
        barlow_bold = asset_dir / "fonts" / "Barlow-Bold.ttf"
        if barlow_regular.exists() and barlow_bold.exists():
            return {
                "xl": pygame.font.Font(str(barlow_bold), style["FS_XL"]),
                "lg": pygame.font.Font(str(barlow_bold), style["FS_LG"]),
                "md": pygame.font.Font(str(barlow_regular), style["FS_MD"]),
                "sm": pygame.font.Font(str(barlow_regular), style["FS_SM"]),
            }

        inter_regular = asset_dir / "fonts" / "Inter-Regular.ttf"
        inter_bold = asset_dir / "fonts" / "Inter-Bold.ttf"
        if inter_regular.exists() and inter_bold.exists():
            return {
                "xl": pygame.font.Font(str(inter_bold), style["FS_XL"]),
                "lg": pygame.font.Font(str(inter_bold), style["FS_LG"]),
                "md": pygame.font.Font(str(inter_regular), style["FS_MD"]),
                "sm": pygame.font.Font(str(inter_regular), style["FS_SM"]),
            }
    except Exception:
        pass

    # System fallback
    return {
        "xl": pygame.font.SysFont(None, style["FS_XL"]),
        "lg": pygame.font.SysFont(None, style["FS_LG"]),
        "md": pygame.font.SysFont(None, style["FS_MD"]),
        "sm": pygame.font.SysFont(None, style["FS_SM"]),
    }
