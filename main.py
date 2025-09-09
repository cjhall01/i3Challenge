import os
import sys
import json
from pathlib import Path
import pygame

from screens.start import run as run_start
from screens.quiz import run as run_quiz
from screens.name_email import run as run_name_email
from screens.leaderboard import run as run_leaderboard
from style import init_style, load_fonts

APP_NAME = "i3Challenge"  # used for %APPDATA% folder
DEBUG = True
USE_FULLSCREEN = True  # set to False for a window while debugging


def log(*args):
    if DEBUG:
        print("[i3Quiz]", *args, flush=True)


def resolve_paths():
    """
    Return dict with APP_DIR, ASSET_DIR, QUESTIONS_PATH, WRITE_DIR, LEADERBOARD_PATH.
    Supports running from source and PyInstaller-frozen exe.
    """
    if getattr(sys, "frozen", False):
        app_dir = Path(sys._MEIPASS)  # type: ignore[attr-defined]
        mode = "frozen"
    else:
        app_dir = Path(__file__).parent
        mode = "source"

    asset_dir = app_dir / "assets"
    data_dir = app_dir / "data"
    questions_path = data_dir / "questions" / "all.json"

    # Writable path (per-user)
    appdata = os.getenv("APPDATA") or str(Path.home())
    write_dir = Path(appdata) / APP_NAME
    write_dir.mkdir(parents=True, exist_ok=True)
    leaderboard_path = write_dir / "leaderboard.csv"

    log(f"Path mode: {mode}")
    log(f"APP_DIR={app_dir}")
    log(f"ASSET_DIR={asset_dir} (exists={asset_dir.exists()})")
    log(f"DATA_DIR={data_dir} (exists={data_dir.exists()})")
    log(f"QUESTIONS_PATH={questions_path} (exists={questions_path.exists()})")
    log(f"WRITE_DIR={write_dir} (exists={write_dir.exists()})")
    log(f"LEADERBOARD_PATH={leaderboard_path}")

    return {
        "APP_DIR": app_dir,
        "ASSET_DIR": asset_dir,
        "QUESTIONS_PATH": questions_path,
        "WRITE_DIR": write_dir,
        "LEADERBOARD_PATH": leaderboard_path,
    }


def validate_questions(questions_path: Path, min_required: int = 8):
    """
    Returns (ok: bool, count: int, error: str|None)
    """
    try:
        text = Path(questions_path).read_text(encoding="utf-8")
    except Exception as e:
        return False, 0, f"Failed to read: {e!r}"

    try:
        data = json.loads(text)
    except Exception as e:
        return False, 0, f"JSON parse error: {e!r}"

    valid = []
    for i, q in enumerate(data):
        try:
            opts = q["options"]
            ai = int(q["answer_index"])
            if isinstance(opts, list) and len(opts) == 4 and 0 <= ai <= 3:
                valid.append(q)
            else:
                log(f"Invalid question at index {i}: bad options/answer_index")
        except Exception as e:
            log(f"Invalid question at index {i}: {e!r}")

    return (len(valid) >= min_required, len(valid), None)


def main():
    pygame.init()
    pygame.display.set_caption("i3 Quiz")

    if USE_FULLSCREEN:
        screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
    else:
        screen = pygame.display.set_mode((1280, 720))

    screen_size = screen.get_size()
    log(f"Screen size: {screen_size}")

    paths = resolve_paths()
    style = init_style(screen_size)
    fonts = load_fonts(style, paths["ASSET_DIR"])

    ok, count, err = validate_questions(paths["QUESTIONS_PATH"], min_required=8)
    log(f"Questions valid? {ok} (valid_count={count}) err={err}")

    running = True
    clock = pygame.time.Clock()

    while running:
        log("Entering Start screen…")
        choice = run_start(screen, fonts, style)
        log(f"Start choice: {choice!r}")

        if choice is None:
            log("User closed app (from Start). Exiting.")
            break

        if choice == "leaderboard":
            log("Opening Leaderboard (view-only)…")
            run_leaderboard(screen, fonts, style, score=None, leaderboard_path=paths["LEADERBOARD_PATH"])
            continue

        # Re-validate right before starting a quiz run (in case file changed)
        ok, count, err = validate_questions(paths["QUESTIONS_PATH"], min_required=8)
        if not ok:
            msg = f"Questions unavailable or < 8 valid (valid_count={count})."
            if err:
                msg += f" Error: {err}"
            log(msg)

            # Show message on screen
            screen.fill(style["BG"])
            txt = fonts["lg"].render(msg, True, style["FG"])
            screen.blit(txt, txt.get_rect(center=(style["W"] // 2, style["H"] // 2)))
            pygame.display.flip()
            pygame.time.wait(2800)
            continue

        log("Starting Quiz…")
        score = run_quiz(screen, fonts, style, questions_path=paths["QUESTIONS_PATH"], num_questions=8)
        log(f"Quiz returned score: {score!r}")

        if score is None:
            log("Quiz aborted (ESC/close). Returning to Start…")
            continue

        log("Opening Name/Email screen…")
        identity = run_name_email(screen, fonts, style, score)
        log(f"Identity returned: {identity!r}")

        if identity is None:
            log("Name/Email aborted. Returning to Start…")
            continue

        log("Updating Leaderboard with new score…")
        run_leaderboard(
            screen, fonts, style,
            score=score,
            leaderboard_path=paths["LEADERBOARD_PATH"],
            identity=identity
        )
        log("Leaderboard finished; back to Start…")

        clock.tick(60)

    pygame.quit()
    log("Pygame quit. Goodbye.")


if __name__ == "__main__":
    main()
