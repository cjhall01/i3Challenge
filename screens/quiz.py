import json
import random
from pathlib import Path
import pygame
from ui import AnswerButton, Button


def load_questions(path: Path):
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    valid = []
    for q in data:
        try:
            opts = q["options"]
            ai = int(q["answer_index"])
            if isinstance(opts, list) and len(opts) == 4 and 0 <= ai <= 3:
                valid.append({
                    "id": q.get("id"),
                    "question": str(q.get("question", "")),
                    "options": [str(o) for o in opts],
                    "answer_index": ai,
                })
        except Exception:
            continue
    return valid

def run(screen, fonts, style, questions_path: Path, num_questions=8):
    w, h = style["W"], style["H"]
    all_qs = load_questions(questions_path)
    if len(all_qs) < num_questions:
        return None

    qs = random.sample(all_qs, num_questions)

    current = 0
    score = 0
    chosen = None

    btn_w = int(w * 0.60)
    btn_h = int(h * 0.09)
    cx = w // 2
    gap = style["GAP"]

    next_rect = pygame.Rect(0, 0, int(w * 0.2), int(h * 0.07))
    next_rect.center = (cx, int(h * 0.86))

    def build_answer_buttons(options):
        btns = []
        top_y = int(h * 0.38)
        for i, text in enumerate(options):
            r = pygame.Rect(0, 0, btn_w, btn_h)
            r.center = (cx, top_y + i * (btn_h + gap))

            def make_handler(ix):
                def _click():
                    nonlocal chosen
                    # allow changing selection before Next
                    chosen = ix
                return _click

            btns.append(AnswerButton(r, text, make_handler(i), style, fonts))
        return btns

    def next_q():
        nonlocal current, chosen, score, answer_buttons
        if chosen is None:
            return  # ignore Next until an answer is chosen
        # commit scoring now
        if chosen == qs[current]["answer_index"]:
            score += 1
        # advance
        current += 1
        chosen = None
        # rebuild only if there are more questions
        if current < num_questions:
            answer_buttons = build_answer_buttons(qs[current]["options"])

    # create Next button
    btn_next = Button(next_rect, "Next", next_q, style, fonts)

    # first set of answers
    answer_buttons = build_answer_buttons(qs[current]["options"])

    clock = pygame.time.Clock()
    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return None
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                return None

            for b in answer_buttons:
                b.handle(event)
            if chosen is not None:
                btn_next.handle(event)

        # 🔒 If we've just advanced past the last question, finish BEFORE drawing
        if current >= num_questions:
            screen.fill(style["BG"])
            fin = fonts["lg"].render(f"Your score: {score} / {num_questions}", True, style["FG"])
            screen.blit(fin, fin.get_rect(center=(w // 2, h // 2)))
            pygame.display.flip()
            pygame.time.wait(1200)
            return score

        # visual selection state
        for idx, b in enumerate(answer_buttons):
            b.selected = (chosen == idx)

        screen.fill(style["BG"])

        header = fonts["lg"].render(f"Question {current + 1} of {num_questions}", True, style["FG"])
        screen.blit(header, header.get_rect(center=(w // 2, int(h * 0.18))))

        q_text = fonts["lg"].render(qs[current]["question"], True, style["FG"])
        screen.blit(q_text, q_text.get_rect(center=(w // 2, int(h * 0.28))))

        for b in answer_buttons:
            b.draw(screen)

        if chosen is not None:
            btn_next.draw(screen)

        pygame.display.flip()
        clock.tick(60)
