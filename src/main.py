import pygame
import sys
import random
from src.config import *
from src.models import Settings, Target, SessionStats
from src.ui import Button, FloatingText, draw_instruction_panel, draw_target, clamp, fmt_time

class AimTrainerGame:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        self.clock = pygame.time.Clock()
        self.fonts = {
            "xl": pygame.font.SysFont("consolas", 48, bold=True),
            "l": pygame.font.SysFont("consolas", 28, bold=True),
            "m": pygame.font.SysFont("consolas", 18)
        }
        
        self.settings = Settings()
        self.state = STATE_START
        self.stats = SessionStats()
        self.target = None
        self.floating = []
        self.time_left = 0.0
        
        self._init_ui()

    def _init_ui(self):
        cx = WIDTH // 2
        # Menu Buttons
        self.btn_start = Button(pygame.Rect(cx-140, 200, 280, 56), "Start Game", PANEL)
        self.btn_instr = Button(pygame.Rect(cx-140, 270, 280, 56), "Instruction", PANEL)
        self.btn_set = Button(pygame.Rect(cx-140, 340, 280, 56), "Settings", PANEL)
        self.btn_exit = Button(pygame.Rect(cx-140, 410, 280, 56), "Exit Game", (58, 40, 40))
        self.btn_back = Button(pygame.Rect(24, HEIGHT-72, 180, 48), "Back", PANEL)
        
        # Pause Buttons
        self.btn_resume = Button(pygame.Rect(cx-140, 240, 280, 56), "Resume", (40, 58, 40))
        self.btn_menu = Button(pygame.Rect(cx-140, 310, 280, 56), "Exit to Menu", (58, 40, 40))
        
        self.panel_rect = pygame.Rect(40, 110, WIDTH - 80, HEIGHT - 200)

        # Settings Adjustment Buttons [+] and [-]
        bw, bh = 44, 44 
        sx = cx + 80    
        dist = 170 

        self.btn_dur_minus = Button(pygame.Rect(sx, 150, bw, bh), "-", PANEL)
        self.btn_dur_plus = Button(pygame.Rect(sx + dist, 150, bw, bh), "+", PANEL)

        self.btn_rad_minus = Button(pygame.Rect(sx, 220, bw, bh), "-", PANEL)
        self.btn_rad_plus = Button(pygame.Rect(sx + dist, 220, bw, bh), "+", PANEL)

        self.btn_ttl_minus = Button(pygame.Rect(sx, 290, bw, bh), "-", PANEL)
        self.btn_ttl_plus = Button(pygame.Rect(sx + dist, 290, bw, bh), "+", PANEL)

        # 3 Nút chỉnh Difficulty
        self.btn_easy = Button(pygame.Rect(sx - 20, 360, 75, bh), "Easy", PANEL)
        self.btn_normal = Button(pygame.Rect(sx + 65, 360, 85, bh), "Normal", PANEL)
        self.btn_hard = Button(pygame.Rect(sx + 160, 360, 75, bh), "Hard", PANEL)

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()

            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                if self.state == STATE_PLAYING: self.state = STATE_PAUSED
                elif self.state == STATE_PAUSED: self.state = STATE_PLAYING
                elif self.state in (STATE_SETTINGS, STATE_INSTRUCTION, STATE_RESULTS): self.state = STATE_START

            if self.state == STATE_START:
                if self.btn_start.clicked(event): self.start_new()
                elif self.btn_instr.clicked(event): self.state = STATE_INSTRUCTION
                elif self.btn_set.clicked(event): self.state = STATE_SETTINGS
                elif self.btn_exit.clicked(event): pygame.quit(); sys.exit()

            # Bắt sự kiện click vào các nút cấu hình
            elif self.state == STATE_SETTINGS:
                if self.btn_back.clicked(event): self.state = STATE_START
                elif self.btn_dur_minus.clicked(event): self.settings.adjust_duration(-10)
                elif self.btn_dur_plus.clicked(event): self.settings.adjust_duration(10)
                elif self.btn_rad_minus.clicked(event): self.settings.adjust_radius(-2)
                elif self.btn_rad_plus.clicked(event): self.settings.adjust_radius(2)
                elif self.btn_ttl_minus.clicked(event): self.settings.adjust_ttl(-50)
                elif self.btn_ttl_plus.clicked(event): self.settings.adjust_ttl(50)
                # Bắt sự kiện 3 nút chế độ
                elif self.btn_easy.clicked(event): self.settings.set_difficulty(0)
                elif self.btn_normal.clicked(event): self.settings.set_difficulty(1)
                elif self.btn_hard.clicked(event): self.settings.set_difficulty(2)
                
            elif self.state in (STATE_INSTRUCTION, STATE_RESULTS):
                if self.btn_back.clicked(event): self.state = STATE_START

            elif self.state == STATE_PAUSED:
                if self.btn_resume.clicked(event): self.state = STATE_PLAYING
                elif self.btn_menu.clicked(event): self.state = STATE_START

            elif self.state == STATE_PLAYING:
                if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    self.handle_click(event.pos)

    def start_new(self):
        self.stats = SessionStats()
        self.time_left = float(self.settings.duration_s)
        self.target = None
        self.floating.clear()
        self.state = STATE_PLAYING

    def handle_click(self, pos):
        now = pygame.time.get_ticks()
        if self.target and self.target.contains_point(pos):
            reaction = self.target.time_alive(now)
            bonus = int(max(0, self.target.ttl_ms - reaction) / self.target.ttl_ms * 50)
            gained = 100 + bonus
            self.stats.score += gained
            self.stats.hits += 1
            self.stats.reaction_times.append(reaction)
            self.floating.append(FloatingText(f"+{gained}", self.target.center, (0, -50), 600, GOOD))
            self.target = None
        else:
            self.stats.misses += 1
            self.floating.append(FloatingText("MISS", pos, (0, -30), 500, BAD))

    def update(self, dt):
        for ft in self.floating: ft.update(dt)
        self.floating = [ft for ft in self.floating if ft.life_ms > 0]

        if self.state == STATE_PLAYING:
            self.time_left -= dt / 1000
            if self.time_left <= 0:
                self.state = STATE_RESULTS
                return
            
            if not self.target:
                t_norm = 1.0 - (self.time_left / self.settings.duration_s)
                r, ttl = self.settings.get_difficulty_at(t_norm)
                x = random.randint(r + 20, WIDTH - r - 20)
                y = random.randint(r + 90, HEIGHT - r - 20)
                self.target = Target(pygame.Vector2(x, y), r, ttl, pygame.time.get_ticks())
            elif self.target.is_expired(pygame.time.get_ticks()):
                self.stats.misses += 1
                self.target = None

    def draw(self):
        self.screen.fill(BG)
        mouse = pygame.mouse.get_pos()
        
        if self.state == STATE_START:
            title = self.fonts["xl"].render("AIM TRAINER", True, WHITE)
            self.screen.blit(title, (WIDTH//2 - title.get_width()//2, 80))
            for b in (self.btn_start, self.btn_instr, self.btn_set, self.btn_exit): b.draw(self.screen, self.fonts["m"], mouse)
        
        elif self.state == STATE_SETTINGS:
            self.screen.blit(self.fonts["xl"].render("SETTINGS", True, WHITE), (40, 40))
            pygame.draw.rect(self.screen, PANEL, self.panel_rect, border_radius=18)
            pygame.draw.rect(self.screen, (60, 60, 80), self.panel_rect, width=2, border_radius=18)
            
            lx = self.panel_rect.x + 40
            
            params = [
                ("Duration (s):", f"{self.settings.duration_s:02d}", self.btn_dur_minus, self.btn_dur_plus, 155),
                ("Start Radius:", f"{self.settings.start_radius:02d}", self.btn_rad_minus, self.btn_rad_plus, 225),
                ("Start TTL (ms):", f"{self.settings.start_ttl_ms:04d}", self.btn_ttl_minus, self.btn_ttl_plus, 295)
            ]
            
            # Vẽ các thông số có nút cộng/trừ
            for label, val, b_min, b_plus, y in params:
                self.screen.blit(self.fonts["l"].render(label, True, WHITE), (lx, y))
                b_min.draw(self.screen, self.fonts["l"], mouse)
                b_plus.draw(self.screen, self.fonts["l"], mouse)
                
                val_surf = self.fonts["l"].render(val, True, ACCENT)
                center_x = b_min.rect.right + (b_plus.rect.left - b_min.rect.right) // 2
                val_rect = val_surf.get_rect(center=(center_x, b_min.rect.centery))
                self.screen.blit(val_surf, val_rect)

            # Vẽ hàng Difficulty với 3 nút bấm
            self.screen.blit(self.fonts["l"].render("Difficulty:", True, WHITE), (lx, 365))
            
            # Đổi màu Highlight cho nút đang được chọn
            diff_buttons = [self.btn_easy, self.btn_normal, self.btn_hard]
            for i, btn in enumerate(diff_buttons):
                original_bg = btn.bg
                original_fg = btn.fg
                
                if self.settings.difficulty == i:
                    btn.bg = ACCENT        # Màu highlight (Xanh)
                    btn.fg = (18, 18, 22)  # Chữ màu tối cho dễ đọc
                    
                btn.draw(self.screen, self.fonts["m"], mouse)
                
                # Trả lại màu cũ cho frame tiếp theo
                btn.bg = original_bg
                btn.fg = original_fg

            self.btn_back.draw(self.screen, self.fonts["m"], mouse)

            self.btn_back.draw(self.screen, self.fonts["m"], mouse)
            
        elif self.state == STATE_INSTRUCTION:
            self.screen.blit(self.fonts["xl"].render("INSTRUCTION", True, WHITE), (40, 40))
            draw_instruction_panel(self.screen, self.fonts["m"], self.panel_rect)
            self.btn_back.draw(self.screen, self.fonts["m"], mouse)
            
        elif self.state in (STATE_PLAYING, STATE_PAUSED):
            self.screen.blit(self.fonts["l"].render(f"Score: {self.stats.score}", True, ACCENT), (20, 20))
            self.screen.blit(self.fonts["l"].render(f"Time: {fmt_time(self.time_left)}", True, WHITE), (WIDTH-200, 20))
            self.screen.blit(self.fonts["m"].render(f"Hits: {self.stats.hits}  Miss: {self.stats.misses}  Acc: {self.stats.accuracy:.1f}%", True, MUTED), (20, 60))
            
            if self.target: draw_target(self.screen, self.target)
            for ft in self.floating: ft.draw(self.screen, self.fonts["m"])
            
            if self.state == STATE_PAUSED:
                overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
                overlay.fill((0, 0, 0, 180))
                self.screen.blit(overlay, (0, 0))
                self.screen.blit(self.fonts["xl"].render("PAUSED", True, WHITE), (WIDTH//2 - 90, 140))
                self.btn_resume.draw(self.screen, self.fonts["m"], mouse)
                self.btn_menu.draw(self.screen, self.fonts["m"], mouse)
                
        elif self.state == STATE_RESULTS:
            self.screen.blit(self.fonts["xl"].render("RESULTS", True, WHITE), (WIDTH//2-100, 60))
            lines = [f"SCORE: {self.stats.score}", f"HITS: {self.stats.hits}", 
                     f"MISSES: {self.stats.misses}", f"ACCURACY: {self.stats.accuracy:.1f}%",
                     f"AVG REACTION: {self.stats.avg_reaction:.0f}ms"]
            for i, line in enumerate(lines):
                self.screen.blit(self.fonts["l"].render(line, True, WHITE if i>0 else ACCENT), (WIDTH//2-150, 160 + i*45))
            self.btn_back.draw(self.screen, self.fonts["m"], mouse)

        pygame.display.flip()

    def run(self):
        while True:
            dt = self.clock.tick(FPS)
            self.handle_events()
            self.update(dt)
            self.draw()