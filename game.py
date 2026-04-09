import pygame
import random
import sys
import settings
import json
import os

pygame.init()
pygame.font.init()

# =========================================================================
# VIRTUAL VECTOR RESOLUTION ENGINE
# =========================================================================
info = pygame.display.Info()
WIDTH, HEIGHT = info.current_w, info.current_h
screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.FULLSCREEN)
pygame.display.set_caption("MindMatrix - AI Enhanced")

# Increased horizontal virtual space to fix squished UI Cards.
VIRTUAL_WIDTH, VIRTUAL_HEIGHT = 800, 600
SCALE = min(WIDTH / VIRTUAL_WIDTH, HEIGHT / VIRTUAL_HEIGHT)
OFFSET_X = (WIDTH - (VIRTUAL_WIDTH * SCALE)) // 2
OFFSET_Y = (HEIGHT - (VIRTUAL_HEIGHT * SCALE)) // 2

def s(value):
    return int(value * SCALE)

def R(x, y, w, h):
    return pygame.Rect(OFFSET_X + s(x), OFFSET_Y + s(y), s(w), s(h))

def P(x, y):
    return (int(OFFSET_X + s(x)), int(OFFSET_Y + s(y)))
# =========================================================================

BG = (12, 14, 20)
CARD_BG = (22, 26, 36)
TILE = (35, 40, 55)
HIGHLIGHT = (0, 255, 204)  
ERROR = (255, 51, 102)     
TEXT = (240, 245, 255)
TEXT_DIM = (160, 170, 190)
BUTTON = (40, 45, 60)
BUTTON_HOVER = (55, 65, 85)
BUTTON_SELECTED = (0, 204, 153)

font = pygame.font.SysFont("segoeui", s(26), bold=True)
title_font = pygame.font.SysFont("segoeui", s(50), bold=True)
small_font = pygame.font.SysFont("segoeui", s(16), bold=True)
h3_font = pygame.font.SysFont("segoeui", s(20), bold=True)
timer_font = pygame.font.SysFont("segoeui", s(55), bold=True)

session_history = []
player_stats = {"correct": 0, "wrong": 0, "total_time": 0, "attempts": 0}
particles = []

# =========================================================================
# HIGHSCORE PERSISTENCE MODULE
# =========================================================================
HIGHSCORE_FILE = "highscore.json"

def load_highscore():
    try:
        if os.path.exists(HIGHSCORE_FILE):
            with open(HIGHSCORE_FILE, "r") as f:
                return json.load(f).get("highest_level", 0)
    except:
        pass
    return 0

def save_highscore(level):
    global global_highscore
    if level > global_highscore:
        global_highscore = level
        try:
            with open(HIGHSCORE_FILE, "w") as f:
                json.dump({"highest_level": global_highscore}, f)
        except:
            pass

global_highscore = load_highscore()


# =========================================================================
# ARTIFICIAL INTELLIGENCE CORE
# =========================================================================
class GameAI:
    def __init__(self):
        self.ai_message = "AI: Calibrating baseline performance..."
        self.speed_multiplier = 1.0
        self.reaction_history = []

    def evaluate(self, reaction_time, is_correct):
        self.reaction_history.append(reaction_time)
        if not is_correct:
            self.ai_message = "AI: Error detected. Decreasing spatial difficulty."
            self.speed_multiplier = min(1.8, self.speed_multiplier + 0.2)
            return
        if reaction_time < 0.8:
            self.ai_message = "AI: High reflex detected. Increasing constraints!"
            self.speed_multiplier = max(0.4, self.speed_multiplier - 0.15)
        elif reaction_time > 2.0:
            self.ai_message = "AI: Slower response. Easing difficulty."
            self.speed_multiplier = min(1.8, self.speed_multiplier + 0.1)
        else:
            self.ai_message = "AI: Steady performance. Maintaining pacing."

    def generate_sequence(self, level, size, time_remaining):
        seq = []
        current = random.randint(0, size*size - 1)
        seq.append(current)
        for _ in range(level - 1):
            panic_mode = time_remaining < 10.0
            
            if self.speed_multiplier > 1.0 or panic_mode:
                neighbors = []
                r, c = current // size, current % size
                for dr, dc in [(-1,0), (1,0), (0,-1), (0,1), (-1,-1), (-1,1), (1,-1), (1,1)]:
                    nr, nc = r + dr, c + dc
                    if 0 <= nr < size and 0 <= nc < size:
                        neighbors.append(nr * size + nc)
                        
                probability = 1.0 if panic_mode else 0.75
                if random.random() < probability and neighbors:
                    current = random.choice(neighbors)
                else:
                    current = random.randint(0, size*size - 1)
            else:
                candidates = []
                r, c = current // size, current % size
                for i in range(size*size):
                    cand_r, cand_c = i // size, i % size
                    dist = abs(cand_r - r) + abs(cand_c - c)
                    if dist > 1:
                        candidates.append(i)
                if candidates:
                    current = random.choice(candidates)
                else:
                    current = random.randint(0, size*size - 1)
            seq.append(current)
        return seq

    def predict_fatigue(self):
        n = len(self.reaction_history)
        if n < 3: return "AI Forecast: Insufficient data points."
        recent_data = self.reaction_history[-8:]
        n_recent = len(recent_data)
        x = list(range(n_recent))
        y = recent_data
        sum_x = sum(x)
        sum_y = sum(y)
        sum_xy = sum([x[i] * y[i] for i in range(n_recent)])
        sum_x2 = sum([x[i] * x[i] for i in range(n_recent)])
        denominator = (n_recent * sum_x2 - sum_x * sum_x)
        if denominator == 0: return "AI Forecast: Processing stable flow."
        slope = (n_recent * sum_xy - sum_x * sum_y) / denominator
        if slope > 0.08: return "AI Forecast: Critical fatigue slope detected."
        elif slope < -0.05: return "AI Forecast: Adaptive optimization (Flow state)."
        else: return "AI Forecast: Cognitive baseline is maintaining."

    def get_show_delay(self): return int(settings.SHOW_DELAY * self.speed_multiplier)
    def get_gap_delay(self): return int(settings.GAP_DELAY * self.speed_multiplier)


game_ai = GameAI()
selected_grid = 1
selected_speed = "medium"

def reset_stats():
    global player_stats, game_ai
    player_stats = {"correct": 0, "wrong": 0, "total_time": 0, "attempts": 0}
    game_ai = GameAI()

def generate_particles(x, y, count=30, color=HIGHLIGHT):
    for _ in range(count):
        particles.append([
            x, y, random.uniform(-s(10), s(10)), random.uniform(-s(10), s(10)), 
            255, color, random.uniform(4, 9)
        ])

def draw_particles():
    for p in particles[:]:
        p[0] += p[2]; p[1] += p[3]; p[4] -= 12
        if p[4] <= 0:
            particles.remove(p)
        else:
            p_radius = s(p[6])
            draw_surface = pygame.Surface((p_radius*2, p_radius*2), pygame.SRCALPHA)
            pygame.draw.circle(draw_surface, (p[5][0], p[5][1], p[5][2], max(0, int(p[4]))), (p_radius, p_radius), p_radius)
            screen.blit(draw_surface, (int(p[0] - p_radius), int(p[1] - p_radius)))

def update_background():
    screen.fill(BG)
    for x_line in range(0, VIRTUAL_WIDTH, 40):
        nx = OFFSET_X + s(x_line)
        pygame.draw.line(screen, (20, 24, 32), (nx, 0), (nx, HEIGHT), max(1, s(1)))
    for y_line in range(0, VIRTUAL_HEIGHT, 40):
        ny = OFFSET_Y + s(y_line)
        pygame.draw.line(screen, (20, 24, 32), (0, ny), (WIDTH, ny), max(1, s(1)))
    draw_particles()

def draw_multiline_text(text, center_x, center_y, text_font=font, color=TEXT):
    lines = text.split("\n")
    line_spacing = text_font.get_linesize()
    total_height = line_spacing * len(lines)
    start_y = center_y - (total_height // 2) + (line_spacing // 2)
    for i, line in enumerate(lines):
        rendered = text_font.render(line, True, color)
        screen.blit(rendered, rendered.get_rect(center=(center_x, start_y + i * line_spacing)))

def draw_overlay(alpha=180):
    overlay = pygame.Surface((WIDTH, HEIGHT))
    overlay.set_alpha(alpha)
    overlay.fill((0, 0, 0))
    screen.blit(overlay, (0, 0))

def draw_button(text, rect, selected=False, font_to_use=font):
    mouse = pygame.mouse.get_pos()
    color = BUTTON_SELECTED if selected else (BUTTON_HOVER if rect.collidepoint(mouse) else BUTTON)
    shadow_rect = rect.copy(); shadow_rect.y += s(4)
    pygame.draw.rect(screen, (5, 6, 8), shadow_rect, border_radius=s(8))
    pygame.draw.rect(screen, color, rect, border_radius=s(8))
    border_color = HIGHLIGHT if selected else (60, 70, 90)
    pygame.draw.rect(screen, border_color, rect, max(1, s(2)), border_radius=s(8))
    text_color = (10, 15, 20) if selected else TEXT
    txt = font_to_use.render(text, True, text_color)
    screen.blit(txt, txt.get_rect(center=rect.center))

# ---------------- GRAPH VISUALIZATION ----------------
def draw_graph():
    cx = VIRTUAL_WIDTH // 2
    while True:
        update_background()
        
        title = title_font.render("Performance AI", True, HIGHLIGHT)
        screen.blit(title, title.get_rect(center=P(cx, 70)))
        
        rec = h3_font.render(f"Max Threshold: Level {global_highscore}", True, HIGHLIGHT)
        screen.blit(rec, rec.get_rect(center=P(cx, 120)))
        
        org_x = cx - 250
        width_g = 500
        pygame.draw.line(screen, TEXT, P(org_x, 420), P(org_x + width_g + 20, 420), max(1, s(4))) # X
        pygame.draw.line(screen, TEXT, P(org_x, 160), P(org_x, 420), max(1, s(4))) # Y
        
        y_label = h3_font.render("Accuracy (%)", True, TEXT_DIM)
        y_label = pygame.transform.rotate(y_label, 90)
        screen.blit(y_label, y_label.get_rect(center=P(org_x - 50, 290)))
        
        x_label = h3_font.render("Session History ->", True, TEXT_DIM)
        screen.blit(x_label, x_label.get_rect(center=P(cx, 455)))

        if len(session_history) < 1:
            draw_multiline_text("Insufficient data.\nComplete a session to train AI.", P(cx, 280)[0], P(cx, 280)[1], font, ERROR)
        elif len(session_history) == 1:
            draw_multiline_text(f"Session 1 Acc: {session_history[0]['acc']:.0f}%\nPlay again to map curve.", P(cx, 280)[0], P(cx, 280)[1], font, HIGHLIGHT)
        else:
            max_games = len(session_history)
            x_step = width_g / max(1, max_games - 1)
            points = []
            for i, data in enumerate(session_history):
                vx = org_x + i * x_step if max_games > 1 else cx
                vy = 420 - (data["acc"] / 100.0) * 260
                px, py = P(vx, vy)
                points.append((px, py))
                pygame.draw.circle(screen, HIGHLIGHT, (int(px), int(py)), s(7))
                pygame.draw.circle(screen, (20,25,35), (int(px), int(py)), s(3))
                lbl = small_font.render(f"{data['acc']:.0f}%", True, TEXT)
                screen.blit(lbl, (px - s(15), py - s(25)))
            if len(points) >= 2:
                pygame.draw.lines(screen, HIGHLIGHT, False, points, max(1, s(4)))

        btn_menu = R(cx - 150, 500, 300, 60)
        draw_button("RETURN TO MENU", btn_menu)

        for event in pygame.event.get():
            if event.type == pygame.QUIT: pygame.quit(); sys.exit()
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE: pygame.quit(); sys.exit()
            if event.type == pygame.MOUSEBUTTONDOWN and btn_menu.collidepoint(event.pos): return

        pygame.display.update()
        pygame.time.delay(30)


# ---------------- MENU ----------------
def main_menu():
    global selected_grid, selected_speed
    cx = VIRTUAL_WIDTH // 2

    while True:
        update_background()

        title_shadow = title_font.render("MindMatrix", True, (0, 80, 64))
        screen.blit(title_shadow, title_shadow.get_rect(center=P(cx + 4, 74)))
        title = title_font.render("MindMatrix", True, HIGHLIGHT)
        screen.blit(title, title.get_rect(center=P(cx, 70)))
        
        sub = h3_font.render("AI-Powered Neural Assessment", True, TEXT_DIM)
        screen.blit(sub, sub.get_rect(center=P(cx, 125)))
        
        hs_text = small_font.render(f"ALL-TIME HIGHSCORE: LEVEL {global_highscore}", True, HIGHLIGHT)
        screen.blit(hs_text, hs_text.get_rect(center=P(cx, 150)))
        
        esc_text = small_font.render("Press ESC to exit system", True, (100, 110, 130))
        screen.blit(esc_text, (s(10), s(10)))

        c_w, c_h = 300, 130
        c_y = 190
        
        # Grid Card dynamically structured
        g_left = cx - c_w - 20
        grid_card = R(g_left, c_y, c_w, c_h)
        shadow_g = grid_card.copy(); shadow_g.y += s(8)
        pygame.draw.rect(screen, (8, 10, 15), shadow_g, border_radius=s(15))
        pygame.draw.rect(screen, CARD_BG, grid_card, border_radius=s(15))
        pygame.draw.rect(screen, (40, 45, 60), grid_card, max(1, s(2)), border_radius=s(15))
        grid_title = small_font.render("MATRIX DENSITY", True, TEXT_DIM)
        screen.blit(grid_title, grid_title.get_rect(center=(grid_card.centerx, grid_card.top + s(25))))

        btn_w, btn_h = 80, 45
        btn_y = c_y + 60
        grid3 = R(g_left + 15, btn_y, btn_w, btn_h)
        grid5 = R(g_left + 110, btn_y, btn_w, btn_h)
        grid7 = R(g_left + 205, btn_y, btn_w, btn_h)
        draw_button("3x3", grid3, selected_grid == 1, font_to_use=small_font)
        draw_button("5x5", grid5, selected_grid == 2, font_to_use=small_font)
        draw_button("7x7", grid7, selected_grid == 3, font_to_use=small_font)

        # Speed card dynamically structured
        s_left = cx + 20
        speed_card = R(s_left, c_y, c_w, c_h)
        shadow_s = speed_card.copy(); shadow_s.y += s(8)
        pygame.draw.rect(screen, (8, 10, 15), shadow_s, border_radius=s(15))
        pygame.draw.rect(screen, CARD_BG, speed_card, border_radius=s(15))
        pygame.draw.rect(screen, (40, 45, 60), speed_card, max(1, s(2)), border_radius=s(15))
        speed_title = small_font.render("AI CLOCK SPEED", True, TEXT_DIM)
        screen.blit(speed_title, speed_title.get_rect(center=(speed_card.centerx, speed_card.top + s(25))))

        slow = R(s_left + 15, btn_y, btn_w, btn_h)
        medium = R(s_left + 110, btn_y, btn_w, btn_h)
        fast = R(s_left + 205, btn_y, btn_w, btn_h)
        draw_button("SLW", slow, selected_speed == "slow", font_to_use=small_font)
        draw_button("MED", medium, selected_speed == "medium", font_to_use=small_font)
        draw_button("FST", fast, selected_speed == "fast", font_to_use=small_font)

        # Bottom Actions
        start = R(cx - 150, 360, 300, 70)
        draw_button("START SURVIVAL MODULE", start, font_to_use=font)
        
        graph_btn = R(cx - 150, 450, 300, 70)
        draw_button("VIEW PERFORMANCE DATA", graph_btn, font_to_use=h3_font)

        for event in pygame.event.get():
            if event.type == pygame.QUIT: pygame.quit(); sys.exit()
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE: pygame.quit(); sys.exit()

            if event.type == pygame.MOUSEBUTTONDOWN:
                if grid3.collidepoint(event.pos): selected_grid = 1; settings.set_grid(1)
                elif grid5.collidepoint(event.pos): selected_grid = 2; settings.set_grid(2)
                elif grid7.collidepoint(event.pos): selected_grid = 3; settings.set_grid(3)
                
                if slow.collidepoint(event.pos): selected_speed = "slow"; settings.set_speed("slow")
                elif medium.collidepoint(event.pos): selected_speed = "medium"; settings.set_speed("medium")
                elif fast.collidepoint(event.pos): selected_speed = "fast"; settings.set_speed("fast")
                
                if start.collidepoint(event.pos):
                    reset_stats()
                    return "start"
                if graph_btn.collidepoint(event.pos):
                    draw_graph()

        pygame.display.update()
        pygame.time.delay(30)


# ---------------- GAME ----------------
def draw_grid(size, highlight_idx=None, highlight_color=HIGHLIGHT):
    update_background()
    
    lvl_text = h3_font.render(f"Acc: {_get_accuracy():.0f}%", True, TEXT)
    screen.blit(lvl_text, P(20, 20))
    
    ai_text = small_font.render(game_ai.ai_message, True, HIGHLIGHT)
    screen.blit(ai_text, P(20, 50))

    board_size = s(400)
    start_x, start_y = P((VIRTUAL_WIDTH - 400)//2, 130)  
    cell = board_size // size
    gap = max(1, s(4))

    for i in range(size):
        for j in range(size):
            rect = pygame.Rect(start_x + j*cell + gap, start_y + i*cell + gap, cell - gap*2, cell - gap*2)
            idx = i*size + j
            color = highlight_color if idx == highlight_idx else TILE
            s_rect = rect.copy(); s_rect.y += max(1, s(3))
            pygame.draw.rect(screen, (10, 12, 16), s_rect, border_radius=s(8))
            if idx == highlight_idx:
                glow_rect = rect.inflate(s(6), s(6))
                pygame.draw.rect(screen, color, glow_rect, border_radius=s(10))
            pygame.draw.rect(screen, color, rect, border_radius=s(8))
            pygame.draw.rect(screen, (20, 25, 35), rect, max(1, s(2)), border_radius=s(8))

def _get_accuracy():
    total = player_stats["correct"] + player_stats["wrong"]
    if total == 0: return 100.0
    return (player_stats["correct"] / total) * 100

def show_sequence(seq, size):
    for i in seq:
        animate_tile(i, size, HIGHLIGHT, game_ai.get_show_delay(), game_ai.get_gap_delay())

def show_text_overlay(msg, delay=1200):
    end_time = pygame.time.get_ticks() + delay
    while pygame.time.get_ticks() < end_time:
        draw_grid(settings.GRID_SIZE)
        draw_overlay(210)
        px, py = P(VIRTUAL_WIDTH//2, VIRTUAL_HEIGHT//2)
        draw_multiline_text(msg, px, py, title_font, TEXT)
        pygame.display.update()
        pygame.time.delay(30)
        for event in pygame.event.get():
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE: pygame.quit(); sys.exit()

def analyze_performance():
    acc = _get_accuracy()
    avg_time = player_stats["total_time"] / max(1, player_stats["attempts"])
    if acc > 80 and avg_time < 1.5: return "Excellent reflexes! 🔥"
    elif acc > 60: return "Stable Assessment 👍"
    else: return "AI suggests more practice 🧠"

def save_session_data(level):
    session_history.append({
        "acc": _get_accuracy(),
        "time": player_stats["total_time"] / max(1, player_stats["attempts"]),
        "level_reached": level
    })

def game_over_screen(message, level):
    save_session_data(level)
    save_highscore(level)
    prognosis = game_ai.predict_fatigue()
    cx = VIRTUAL_WIDTH // 2
    
    while True:
        update_background()
        draw_grid(settings.GRID_SIZE)
        draw_overlay(230)

        title = title_font.render(message, True, TEXT)
        screen.blit(title, title.get_rect(center=P(cx, 90)))
        
        acc = _get_accuracy()
        stats_text = f"Accuracy: {acc:.1f}%\nAvg Time: {player_stats['total_time']/max(1, player_stats['attempts']):.2f}s"
        px, py = P(cx, 200)
        draw_multiline_text(stats_text, px, py, font, HIGHLIGHT)
        
        prog_text = h3_font.render(prognosis, True, ERROR)
        screen.blit(prog_text, prog_text.get_rect(center=P(cx, 310)))

        notice_text = small_font.render("Data safely stored to Performance Graph.", True, TEXT_DIM)
        screen.blit(notice_text, notice_text.get_rect(center=P(cx, 360)))

        btn_menu = R(cx - 150, 420, 300, 65)
        draw_button("RETURN TO MAIN MENU", btn_menu)

        for event in pygame.event.get():
            if event.type == pygame.QUIT: pygame.quit(); sys.exit()
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE: pygame.quit(); sys.exit()
            if event.type == pygame.MOUSEBUTTONDOWN and btn_menu.collidepoint(event.pos): return "menu"

        pygame.display.update()
        pygame.time.delay(30)

def animate_tile(index, size, target_color, show_delay, gap_delay):
    end_show = pygame.time.get_ticks() + show_delay
    while pygame.time.get_ticks() < end_show:
        draw_grid(size, highlight_idx=index, highlight_color=target_color)
        pygame.display.update()
        pygame.time.delay(30)
        for e in pygame.event.get():
            if e.type == pygame.KEYDOWN and e.key == pygame.K_ESCAPE: pygame.quit(); sys.exit()
    
    end_gap = pygame.time.get_ticks() + gap_delay
    while pygame.time.get_ticks() < end_gap:
        draw_grid(size)
        pygame.display.update()
        pygame.time.delay(30)
        for e in pygame.event.get():
            if e.type == pygame.KEYDOWN and e.key == pygame.K_ESCAPE: pygame.quit(); sys.exit()

def run_game():
    while True:
        action = main_menu()

        if action == "start":
            level = 1
            max_level = 99
            timer_seconds = 30.0
            cx = VIRTUAL_WIDTH // 2

            show_text_overlay("SYS: Initialization\nCommencing...", 1200)

            playing = True

            while playing:
                size = settings.GRID_SIZE
                seq = game_ai.generate_sequence(level, size, timer_seconds)
                user = []

                draw_grid(size)
                pygame.display.update()
                
                show_text_overlay(f"Level {level}", 700)
                show_sequence(seq, size)
                
                start_time = pygame.time.get_ticks()
                last_tick = pygame.time.get_ticks()
                waiting = True

                while waiting:
                    current_tick = pygame.time.get_ticks()
                    dt = (current_tick - last_tick) / 1000.0
                    last_tick = current_tick
                    
                    timer_seconds -= dt
                    
                    if timer_seconds <= 0:
                        timer_seconds = 0
                        game_ai.evaluate(10.0, False) # Heavy AI penalty
                        result = game_over_screen("TIME DEPLETED", level)
                        if result == "menu":
                            playing, waiting = False, False
                            break

                    draw_grid(size)
                    
                    lvl_text = h3_font.render(f"Level: {level}/{max_level}", True, TEXT)
                    screen.blit(lvl_text, P(VIRTUAL_WIDTH - 160, 20))
                    record_text = small_font.render(f"Record: Lvl {max(level, global_highscore)}", True, HIGHLIGHT)
                    screen.blit(record_text, P(VIRTUAL_WIDTH - 160, 48))
                    
                    t_color = HIGHLIGHT if timer_seconds > 10.0 else ERROR
                    t_str = f"{max(0, timer_seconds):.1f}s"
                    clock_surface = timer_font.render(t_str, True, t_color)
                    screen.blit(clock_surface, clock_surface.get_rect(center=P(cx, 50)))

                    pygame.display.update()
                    pygame.time.delay(16)

                    for event in pygame.event.get():
                        if event.type == pygame.QUIT: pygame.quit(); sys.exit()
                        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE: pygame.quit(); sys.exit()

                        if event.type == pygame.MOUSEBUTTONDOWN:
                            x, y = event.pos

                            start_x, start_y = P((VIRTUAL_WIDTH - 400)//2, 130)
                            board_size = s(400)
                            
                            if x < start_x or x > start_x + board_size or y < start_y or y > start_y + board_size:
                                continue

                            cell_size = board_size // size
                            col = (x - start_x) // cell_size
                            row = (y - start_y) // cell_size
                            
                            if col >= size or row >= size: continue
                                
                            cell_idx = row * size + col
                            user.append(cell_idx)
                            is_correct = (user[-1] == seq[len(user)-1])

                            reaction_time = (pygame.time.get_ticks() - start_time) / 1000.0

                            if not is_correct:
                                timer_seconds -= 8.0 
                                generate_particles(x, y, 40, ERROR)
                                animate_tile(cell_idx, size, ERROR, 400, 100)
                                player_stats["total_time"] += reaction_time
                                player_stats["attempts"] += 1
                                player_stats["wrong"] += 1
                                game_ai.evaluate(reaction_time, False)

                                if timer_seconds <= 0:
                                    timer_seconds = 0
                                    result = game_over_screen("TIME DEPLETED", level)
                                    if result == "menu":
                                        playing, waiting = False, False
                                        break
                                else:
                                    feedback = analyze_performance()
                                    show_text_overlay(f"Sequence Broken!\n-8 Sec Penalty\n{feedback}", 1500)
                                    waiting = False
                                    break
                            else:
                                generate_particles(x, y, 35, HIGHLIGHT)
                                animate_tile(cell_idx, size, HIGHLIGHT, 200, 50)
                                
                                if len(user) == len(seq):
                                    timer_seconds += 5.0 
                                    player_stats["total_time"] += reaction_time
                                    player_stats["attempts"] += 1
                                    player_stats["correct"] += 1
                                    game_ai.evaluate(reaction_time, True)
                                    
                                    feedback = analyze_performance()
                                    show_text_overlay(f"Success Sequence\n+5 Sec Added!\n{feedback}", 1000)
                                    
                                    if _get_accuracy() > 85: level += 2
                                    else: level += 1

                                    if level > max_level:
                                        result = game_over_screen("SYSTEM DEFEATED", level)
                                        if result == "menu":
                                            playing, waiting = False, False
                                            break

                                    waiting = False
                                    break

if __name__ == "__main__":
    run_game()
