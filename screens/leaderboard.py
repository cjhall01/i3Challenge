from pathlib import Path
import csv
import time
import pygame
from ui import Button

HEADERS = ["timestamp", "name", "email", "score"]


def read_rows(path: Path):
    rows = []
    if Path(path).exists():
        with open(path, newline="", encoding="utf-8") as f:
            r = csv.DictReader(f)
            for row in r:
                try:
                    rows.append({
                        "timestamp": float(row.get("timestamp", "0") or 0),
                        "name": row.get("name", ""),
                        "email": row.get("email", ""),
                        "score": int(row.get("score", "0") or 0),
                    })
                except Exception:
                    continue
    return rows


def write_rows(path: Path, rows):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=HEADERS)
        w.writeheader()
        for row in rows:
            w.writerow(row)


def clear_leaderboard_file(path: Path):
    """Wipe the CSV to header-only."""
    write_rows(path, [])


def upsert_score(path: Path, name: str, email: str, score: int):
    rows = read_rows(path)
    rows.append({"timestamp": time.time(), "name": name, "email": email, "score": score})
    rows.sort(key=lambda x: (x["score"], x["timestamp"]), reverse=True)
    rows = rows[:10]  # keep Top 10 only
    write_rows(path, rows)
    return rows


def _timestamp():
    return time.strftime("%Y-%m-%d_%H%M%S")


def export_leaderboard_copy(src_path: Path, dest_dir: Path) -> Path:
    """
    Export a copy of the current leaderboard CSV to dest_dir with a timestamped filename.
    Ensures header is present even if no rows.
    """
    dest_dir.mkdir(parents=True, exist_ok=True)
    out_path = dest_dir / f"i3Quiz_leaderboard_{_timestamp()}.csv"

    rows = read_rows(src_path)
    with open(out_path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=HEADERS)
        w.writeheader()
        for r in rows:
            w.writerow(r)
    return out_path


def run(screen, fonts, style, score, leaderboard_path: Path, identity=None):
    w, h = style["W"], style["H"]

    if score is not None and identity is not None:
        rows = upsert_score(leaderboard_path, identity["name"], identity.get("email", ""), int(score))
    else:
        rows = read_rows(leaderboard_path)
        rows.sort(key=lambda x: (x["score"], x["timestamp"]), reverse=True)
        rows = rows[:10]

    # Buttons: Clear (left), Export (middle), Exit (right)
    clear_btn = Button(pygame.Rect(0, 0, int(w * 0.24), int(h * 0.07)), "Clear (hold)", None, style, fonts)
    clear_btn.rect.center = (int(w * 0.24), int(h * 0.88))

    export_btn = Button(pygame.Rect(0, 0, int(w * 0.30), int(h * 0.07)), "Export leaderboard to CSV", None, style, fonts)
    export_btn.rect.center = (int(w * 0.50), int(h * 0.88))

    exit_btn = Button(pygame.Rect(0, 0, int(w * 0.18), int(h * 0.07)), "Exit", None, style, fonts)
    exit_btn.rect.center = (int(w * 0.76), int(h * 0.88))

    # Hold-to-confirm state for Clear
    holding = False
    hold_started = 0
    HOLD_MS = 1500
    toast_until = 0
    toast_text = ""

    clock = pygame.time.Clock()
    title = fonts["xl"].render("Leaderboard", True, style["FG"])

    # Table layout
    col_rank_x = int(w * 0.25)
    col_name_x = int(w * 0.50)
    col_score_x = int(w * 0.75)
    header_y = int(h * 0.26)
    row_start_y = int(h * 0.32)
    row_h = int(h * 0.06)

    hdr_rank = fonts["md"].render("Rank", True, style["FG"])
    hdr_name = fonts["md"].render("Name", True, style["FG"])
    hdr_score = fonts["md"].render("Score", True, style["FG"])

    desktop_dir = Path.home() / "Desktop"

    while True:
        now = pygame.time.get_ticks()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                return

            # Optional keyboard shortcuts
            if event.type == pygame.KEYDOWN:
                # Ctrl+Shift+C → Clear
                if (event.key == pygame.K_c) and (event.mod & pygame.KMOD_CTRL) and (event.mod & pygame.KMOD_SHIFT):
                    clear_leaderboard_file(leaderboard_path)
                    rows = []
                    toast_text = "Leaderboard cleared"
                    toast_until = now + 1500

                # Ctrl+E → Export
                if (event.key == pygame.K_e) and (event.mod & pygame.KMOD_CTRL):
                    out = export_leaderboard_copy(leaderboard_path, desktop_dir)
                    toast_text = f"Exported to Desktop: {out.name}"
                    toast_until = now + 2000

            # Handle Exit
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if exit_btn.rect.collidepoint(event.pos):
                    return

            # Handle Export click
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if export_btn.rect.collidepoint(event.pos):
                    out = export_leaderboard_copy(leaderboard_path, desktop_dir)
                    toast_text = f"Exported to Desktop: {out.name}"
                    toast_until = now + 2000

            # Handle hold-to-clear
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if clear_btn.rect.collidepoint(event.pos):
                    holding = True
                    hold_started = now
            if event.type == pygame.MOUSEBUTTONUP and event.button == 1:
                holding = False

        # If holding long enough, clear
        if holding and (now - hold_started) >= HOLD_MS:
            holding = False
            clear_leaderboard_file(leaderboard_path)
            rows = []
            toast_text = "Leaderboard cleared"
            toast_until = now + 1500

        # Draw UI
        screen.fill(style["BG"])
        screen.blit(title, title.get_rect(center=(w // 2, int(h * 0.18))))

        # Header
        screen.blit(hdr_rank, hdr_rank.get_rect(center=(col_rank_x, header_y)))
        screen.blit(hdr_name, hdr_name.get_rect(center=(col_name_x, header_y)))
        screen.blit(hdr_score, hdr_score.get_rect(center=(col_score_x, header_y)))

        # Rows
        y = row_start_y
        for i in range(10):
            if i < len(rows):
                r = rows[i]
                name_text = r["name"]
                score_text = str(r["score"])
            else:
                name_text = "-"
                score_text = "-"

            rank_s = fonts["md"].render(str(i + 1), True, style["FG"])
            name_s = fonts["md"].render(name_text, True, style["FG"])
            score_s = fonts["md"].render(score_text, True, style["FG"])

            screen.blit(rank_s, rank_s.get_rect(center=(col_rank_x, y)))
            screen.blit(name_s, name_s.get_rect(center=(col_name_x, y)))
            screen.blit(score_s, score_s.get_rect(center=(col_score_x, y)))

            pygame.draw.line(
                screen, style["BTN_BORDER"],
                (int(w * 0.2), y + int(row_h * 0.45)),
                (int(w * 0.8), y + int(row_h * 0.45)),
                1
            )
            y += row_h

        # Draw buttons
        clear_btn.draw(screen)
        export_btn.draw(screen)
        exit_btn.draw(screen)

        # Hold progress bar
        if holding:
            pct = min(1.0, (now - hold_started) / HOLD_MS)
            bar_w = int(clear_btn.rect.width * pct)
            bar_h = 6
            bar_x = clear_btn.rect.x
            bar_y = clear_btn.rect.bottom + 8
            pygame.draw.rect(screen, style["ACCENT"], (bar_x, bar_y, bar_w, bar_h))

        # Toast
        if now < toast_until and toast_text:
            toast = fonts["sm"].render(toast_text, True, style["FG"])
            box = toast.get_rect(center=(w // 2, int(h * 0.82)))
            pygame.draw.rect(screen, style["ACCENT2"], box.inflate(28, 14), border_radius=style["RADIUS"])
            screen.blit(toast, box)

        pygame.display.flip()
        clock.tick(60)
