import pygame
from ui import TextInput, Button, Keyboard


def run(screen, fonts, style, score):
    w, h = style["W"], style["H"]

    name_input = TextInput(pygame.Rect(0, 0, int(w * 0.5), int(h * 0.08)), "Your name (required)", fonts, style)
    email_input = TextInput(pygame.Rect(0, 0, int(w * 0.5), int(h * 0.08)), "Email (optional)", fonts, style, kind="email")
    name_input.rect.center = (w // 2, int(h * 0.45))
    email_input.rect.center = (w // 2, int(h * 0.58))

    submit_ok = {"ok": False}
    submit_btn = Button(pygame.Rect(0, 0, int(w * 0.2), int(h * 0.07)), "Submit",
                        lambda: submit_ok.__setitem__("ok", True), style, fonts)
    submit_btn.rect.center = (w // 2, int(h * 0.75))

    # On-screen keyboard
    kb_center_y = int(h * 0.80)
    keyboard = Keyboard(center=(w // 2, kb_center_y), style=style, fonts=fonts)
    active_input = name_input  # default

    clock = pygame.time.Clock()

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return None
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                return None

            name_input.handle(event)
            email_input.handle(event)

            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if name_input.rect.collidepoint(event.pos):
                    active_input = name_input
                elif email_input.rect.collidepoint(event.pos):
                    active_input = email_input

            keyboard.handle(event, active_input)
            submit_btn.handle(event)

        screen.fill(style["BG"])
        title = fonts["lg"].render(f"Score: {score} / 8", True, style["FG"])
        screen.blit(title, title.get_rect(center=(w // 2, int(h * 0.20))))

        name_input.draw(screen)
        email_input.draw(screen)

        valid_name = len(name_input.text.strip()) >= 2
        if not valid_name:
            hint = fonts["sm"].render("Please enter your name to continue", True, style["FG"])
            screen.blit(hint, hint.get_rect(center=(w // 2, int(h * 0.68))))

        submit_btn.draw(screen)

        # Draw which field is active
        active_label = "Name" if active_input is name_input else "Email"
        active_txt = fonts["sm"].render(f"Typing into: {active_label}", True, style["FG"])
        screen.blit(active_txt, active_txt.get_rect(center=(w // 2, int(h * 0.70))))

        keyboard.draw(screen)

        pygame.display.flip()
        clock.tick(60)

        if submit_ok["ok"]:
            if not valid_name:
                submit_ok["ok"] = False
            else:
                return {"name": name_input.text.strip(), "email": email_input.text.strip()}
