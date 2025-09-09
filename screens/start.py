import pygame
from ui import Button


def run(screen, fonts, style):
    """
    Return:
      - 'start' if Start Quiz pressed
      - 'leaderboard' if Leaderboard pressed
      - None to quit
    """
    w, h = style["W"], style["H"]

    choice = {"val": None}

    btn_w = int(w * 0.35)
    btn_h = int(h * 0.08)
    cx = w // 2

    start_rect = pygame.Rect(0, 0, btn_w, btn_h)
    start_rect.center = (cx, int(h * 0.45))
    lb_rect = pygame.Rect(0, 0, btn_w, btn_h)
    lb_rect.center = (cx, int(h * 0.58))

    def on_start():
        choice["val"] = "start"

    def on_lb():
        choice["val"] = "leaderboard"

    btn_start = Button(start_rect, "Start Quiz", on_start, style, fonts)
    btn_lb = Button(lb_rect, "Leaderboard", on_lb, style, fonts)

    clock = pygame.time.Clock()
    title = fonts["xl"].render("i3 Quiz", True, style["FG"])

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return None
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                return None
            btn_start.handle(event)
            btn_lb.handle(event)

        screen.fill(style["BG"])
        screen.blit(title, title.get_rect(center=(w // 2, int(h * 0.25))))
        btn_start.draw(screen)
        btn_lb.draw(screen)

        pygame.display.flip()
        clock.tick(60)

        if choice["val"]:
            return choice["val"]
