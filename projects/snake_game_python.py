import pygame
import random
import math
import sys

# Initialize Pygame
pygame.init()

# --- CONSTANTS ---
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
GRID_SIZE = 20
GRID_WIDTH = SCREEN_WIDTH // GRID_SIZE
GRID_HEIGHT = (SCREEN_HEIGHT - 60) // GRID_SIZE  # Leave 60px at top for HUD
HUD_HEIGHT = 60
FPS = 60

# Colors (RGB)
COLOR_BG_DARK   = (15, 23, 42)
COLOR_BG_LIGHT  = (30, 41, 59)
COLOR_GRID_LINE = (51, 65, 85)
COLOR_WHITE     = (248, 250, 252)
COLOR_SNAKE_HD  = (34, 197, 94)
COLOR_SNAKE_BD  = (22, 163, 74)
COLOR_FOOD      = (239, 68, 68)
COLOR_GOLD      = (234, 179, 8)
COLOR_BLUE      = (59, 130, 246)
COLOR_PURPLE    = (168, 85, 247)
COLOR_OBSTACLE  = (100, 116, 139)
COLOR_TEXT_MUTED= (148, 163, 184)

# Directions
DIR_UP    = (0, -1)
DIR_DOWN  = (0, 1)
DIR_LEFT  = (-1, 0)
DIR_RIGHT = (1, 0)

# Game States
STATE_MENU         = "menu"
STATE_PLAYING      = "playing"
STATE_PAUSED       = "paused"
STATE_GAMEOVER     = "gameover"
STATE_INSTRUCTIONS = "instructions"

# --- SOUND STRUCTURAL STUB ---
class SoundEffects:
    @staticmethod
    def play_click(): pass
    @staticmethod
    def play_eat(): pass
    @staticmethod
    def play_level_up(): pass
    @staticmethod
    def play_powerup(): pass
    @staticmethod
    def play_crash(): pass

# --- VISUAL EFFECTS SYSTEMS ---
class Particle:
    def __init__(self, x, y, color):
        self.x = x
        self.y = y
        self.vx = random.uniform(-2, 2)
        self.vy = random.uniform(-2, 2)
        self.lifetime = random.randint(20, 40)
        self.max_lifetime = self.lifetime
        self.color = color
        self.size = random.randint(3, 6)

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.lifetime -= 1

    def draw(self, surface):
        if self.lifetime > 0:
            alpha = int((self.lifetime / self.max_lifetime) * 255)
            s = pygame.Surface((self.size * 2, self.size * 2), pygame.SRCALPHA)
            pygame.draw.circle(s, (*self.color, alpha), (self.size, self.size), self.size)
            surface.blit(s, (int(self.x - self.size), int(self.y - self.size)))

class FloatingText:
    def __init__(self, x, y, text, color, font):
        self.x = x
        self.y = y
        self.text = text
        self.color = color
        self.font = font
        self.lifetime = 45
        self.vy = -1.0

    def update(self):
        self.y += self.vy
        self.lifetime -= 1

    def draw(self, surface):
        if self.lifetime > 0:
            alpha = int((self.lifetime / 45) * 255)
            t_surf = self.font.render(self.text, True, self.color)
            s = pygame.Surface(t_surf.get_size(), pygame.SRCALPHA)
            s.blit(t_surf, (0, 0))
            # Set alpha channel manually
            for x in range(s.get_width()):
                for y in range(s.get_height()):
                    r, g, b, a = s.get_at((x, y))
                    if a > 0:
                        s.set_at((x, y), (r, g, b, alpha))
            surface.blit(s, (int(self.x - s.get_width() // 2), int(self.y)))

# --- GAME ENTITIES ---
class Snake:
    def __init__(self):
        self.body = [(GRID_WIDTH // 2, GRID_HEIGHT // 2), 
                     (GRID_WIDTH // 2, GRID_HEIGHT // 2 + 1), 
                     (GRID_WIDTH // 2, GRID_HEIGHT // 2 + 2)]
        self.direction = DIR_UP
        self.next_direction = DIR_UP
        self.grow_pending = 0
        self.pulse_time = 0

    def handle_input(self, keys):
        if (keys[pygame.K_w] or keys[pygame.K_UP]) and self.direction != DIR_DOWN:
            self.next_direction = DIR_UP
        elif (keys[pygame.K_s] or keys[pygame.K_DOWN]) and self.direction != DIR_UP:
            self.next_direction = DIR_DOWN
        elif (keys[pygame.K_a] or keys[pygame.K_LEFT]) and self.direction != DIR_RIGHT:
            self.next_direction = DIR_LEFT
        elif (keys[pygame.K_d] or keys[pygame.K_RIGHT]) and self.direction != DIR_LEFT:
            self.next_direction = DIR_RIGHT

    def move(self):
        self.direction = self.next_direction
        head_x, head_y = self.body[0]
        dx, dy = self.direction
        new_head = (head_x + dx, head_y + dy)
        
        self.body.insert(0, new_head)
        if self.grow_pending > 0:
            self.grow_pending -= 1
        else:
            self.body.pop()

    def draw(self, surface, interpolation_progress, ghost_mode_active):
        self.pulse_time += 0.1
        for idx, segment in enumerate(self.body):
            # Map grid coordinates back to screen positions
            seg_x = segment[0] * GRID_SIZE
            seg_y = segment[1] * GRID_SIZE + HUD_HEIGHT
            
            # Base color layout
            if idx == 0:
                color = COLOR_SNAKE_HD
            else:
                # Slight gradient coloring for the body segments
                green_channel = max(100, 163 - (idx * 3))
                color = (22, green_channel, 74)

            if ghost_mode_active:
                color = (147, 197, 253) # Light Blue Ghost Variant

            # Calculate growth pulsing/animation offsets
            size_offset = 0
            if self.grow_pending > 0 and idx == 0:
                size_offset = int(math.sin(self.pulse_time * 2) * 3)

            rect = pygame.Rect(seg_x + 1 - size_offset, seg_y + 1 - size_offset, 
                               GRID_SIZE - 2 + (size_offset * 2), GRID_SIZE - 2 + (size_offset * 2))
            pygame.draw.rect(surface, color, rect, border_radius=4)

            # Draw Eyes onto Head segment
            if idx == 0:
                eye_size = 3
                eye_color = COLOR_WHITE if not ghost_mode_active else COLOR_BG_DARK
                if self.direction == DIR_UP or self.direction == DIR_DOWN:
                    pygame.draw.circle(surface, eye_color, (seg_x + 5, seg_y + 10), eye_size)
                    pygame.draw.circle(surface, eye_color, (seg_x + GRID_SIZE - 5, seg_y + 10), eye_size)
                else:
                    pygame.draw.circle(surface, eye_color, (seg_x + 10, seg_y + 5), eye_size)
                    pygame.draw.circle(surface, eye_color, (seg_x + 10, seg_y + GRID_SIZE - 5), eye_size)

class Food:
    def __init__(self, snake_body, obstacles):
        self.position = (0, 0)
        self.pulse_angle = 0.0
        self.randomize_position(snake_body, obstacles)

    def randomize_position(self, snake_body, obstacles):
        while True:
            pos = (random.randint(0, GRID_WIDTH - 1), random.randint(0, GRID_HEIGHT - 1))
            if pos not in snake_body and pos not in obstacles:
                self.position = pos
                break

    def draw(self, surface):
        self.pulse_angle += 0.1
        pulse_scale = 1.0 + math.sin(self.pulse_angle) * 0.15
        
        center_x = self.position[0] * GRID_SIZE + GRID_SIZE // 2
        center_y = self.position[1] * GRID_SIZE + HUD_HEIGHT + GRID_SIZE // 2
        radius = int((GRID_SIZE // 2 - 2) * pulse_scale)

        pygame.draw.circle(surface, COLOR_FOOD, (center_x, center_y), radius)
        # Decorative specular shine highlight
        pygame.draw.circle(surface, COLOR_WHITE, (center_x - radius // 3, center_y - radius // 3), radius // 4)

class PowerUp:
    TYPE_GHOST      = "ghost"
    TYPE_MULTIPLIER = "multiplier"
    TYPE_SLOW       = "slow"

    def __init__(self, snake_body, obstacles, food_pos):
        self.position = (0, 0)
        self.type = random.choice([self.TYPE_GHOST, self.TYPE_MULTIPLIER, self.TYPE_SLOW])
        self.lifetime = 360 # Visible for 6 seconds at 60fps
        self.pulse_angle = 0.0
        self.randomize_position(snake_body, obstacles, food_pos)
        
        if self.type == self.TYPE_GHOST:
            self.color = COLOR_BLUE
        elif self.type == self.TYPE_MULTIPLIER:
            self.color = COLOR_GOLD
        else:
            self.color = COLOR_PURPLE

    def randomize_position(self, snake_body, obstacles, food_pos):
        while True:
            pos = (random.randint(0, GRID_WIDTH - 1), random.randint(0, GRID_HEIGHT - 1))
            if pos not in snake_body and pos not in obstacles and pos != food_pos:
                self.position = pos
                break

    def update(self):
        self.lifetime -= 1

    def draw(self, surface):
        self.pulse_angle += 0.15
        center_x = self.position[0] * GRID_SIZE + GRID_SIZE // 2
        center_y = self.position[1] * GRID_SIZE + HUD_HEIGHT + GRID_SIZE // 2
        
        # Animate rotation/polygon size morphing
        size = int((GRID_SIZE // 2 - 1) * (1.0 + math.sin(self.pulse_angle) * 0.1))
        
        points = [
            (center_x, center_y - size),
            (center_x + size, center_y),
            (center_x, center_y + size),
            (center_x - size, center_y)
        ]
        pygame.draw.polygon(surface, self.color, points)
        pygame.draw.polygon(surface, COLOR_WHITE, points, 1)

# --- CORE GAME ENGINE CONTROLLER ---
class Game:
    def __init__(self):
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Neon Snake Arcade")
        self.clock = pygame.time.Clock()
        
        # Load System Fonts
        self.font_large = pygame.font.SysFont("Impact", 54)
        self.font_medium = pygame.font.SysFont("Arial", 28, bold=True)
        self.font_small = pygame.font.SysFont("Arial", 16, bold=True)

        self.state = STATE_MENU
        self.high_score = 0
        self.menu_selection = 0
        self.screen_shake = 0
        self.flash_alpha = 0
        
        self.reset_session()

    def reset_session(self):
        self.snake = Snake()
        self.obstacles = []
        self.food = Food(self.snake.body, self.obstacles)
        self.powerup = None

        self.score = 0
        self.level = 1
        self.food_eaten_this_level = 0
        self.start_ticks = pygame.time.get_ticks()
        self.elapsed_seconds = 0
        
        # Buff timers
        self.ghost_timer = 0
        self.multiplier_timer = 0
        self.slow_timer = 0

        # Game Tick Loop Mechanics
        self.move_cooldown = 0
        self.particles = []
        self.floating_texts = []

    def spawn_obstacles(self):
        self.obstacles.clear()
        if self.level >= 3:
            # Add static blocks based on level configurations safely
            num_obstacles = min(12, (self.level - 2) * 3)
            for _ in range(num_obstacles):
                while True:
                    pos = (random.randint(2, GRID_WIDTH - 3), random.randint(2, GRID_HEIGHT - 3))
                    # Avoid spawning on head vector paths or food points
                    if pos not in self.snake.body and pos != self.food.position:
                        # Make sure it doesn't form immediate traps
                        self.obstacles.append(pos)
                        break

    def get_current_speed_delay(self):
        # Calculates frames wait period per step down ticks
        if self.slow_timer > 0:
            return 12  # Steady slow frame tick rate
        base_speed = max(3, 10 - (self.level))
        return base_speed

    def trigger_shake(self, amount=8):
        self.screen_shake = amount

    def handle_level_up(self):
        self.level += 1
        self.food_eaten_this_level = 0
        SoundEffects.play_level_up()
        self.spawn_obstacles()
        
        center_x = SCREEN_WIDTH // 2
        center_y = SCREEN_HEIGHT // 2
        self.floating_texts.append(
            FloatingText(center_x, center_y, f"LEVEL UP: {self.level}", COLOR_GOLD, self.font_large)
        )

    def process_events(self):
        keys = pygame.key.get_pressed()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if event.type == pygame.KEYDOWN:
                if self.state == STATE_MENU:
                    if event.key in (pygame.K_w, pygame.K_UP):
                        self.menu_selection = (self.menu_selection - 1) % 2
                        SoundEffects.play_click()
                    elif event.key in (pygame.K_s, pygame.K_DOWN):
                        self.menu_selection = (self.menu_selection + 1) % 2
                        SoundEffects.play_click()
                    elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                        SoundEffects.play_click()
                        if self.menu_selection == 0:
                            self.reset_session()
                            self.state = STATE_PLAYING
                        else:
                            self.state = STATE_INSTRUCTIONS

                elif self.state == STATE_INSTRUCTIONS:
                    if event.key in (pygame.K_ESCAPE, pygame.K_RETURN, pygame.K_SPACE):
                        SoundEffects.play_click()
                        self.state = STATE_MENU

                elif self.state == STATE_PLAYING:
                    if event.key == pygame.K_p:
                        self.state = STATE_PAUSED
                        SoundEffects.play_click()
                    elif event.key == pygame.K_ESCAPE:
                        self.state = STATE_MENU
                        SoundEffects.play_click()

                elif self.state == STATE_PAUSED:
                    if event.key in (pygame.K_p, pygame.K_ESCAPE, pygame.K_RETURN, pygame.K_SPACE):
                        self.state = STATE_PLAYING
                        SoundEffects.play_click()

                elif self.state == STATE_GAMEOVER:
                    if event.key == pygame.K_r:
                        SoundEffects.play_click()
                        self.reset_session()
                        self.state = STATE_PLAYING
                    elif event.key == pygame.K_ESCAPE:
                        SoundEffects.play_click()
                        self.state = STATE_MENU

        if self.state == STATE_PLAYING:
            self.snake.handle_input(keys)

    def update(self):
        # Update flash screen transitions decay rate
        if self.flash_alpha > 0:
            self.flash_alpha = max(0, self.flash_alpha - 15)

        if self.state != STATE_PLAYING:
            return

        # Handle system session time elapsed metric clocks counters
        self.elapsed_seconds = (pygame.time.get_ticks() - self.start_ticks) // 1000

        # Decrement operational active buffs counters
        if self.ghost_timer > 0: self.ghost_timer -= 1
        if self.multiplier_timer > 0: self.multiplier_timer -= 1
        if self.slow_timer > 0: self.slow_timer -= 1

        # Process Visual Systems Arrays Updates
        for p in self.particles[:]:
            p.update()
            if p.lifetime <= 0: self.particles.remove(p)

        for ft in self.floating_texts[:]:
            ft.update()
            if ft.lifetime <= 0: self.floating_texts.remove(ft)

        if self.powerup:
            self.powerup.update()
            if self.powerup.lifetime <= 0:
                self.powerup = None

        # Execute fixed grid step game movement clock loop
        self.move_cooldown += 1
        if self.move_cooldown >= self.get_current_speed_delay():
            self.move_cooldown = 0
            self.snake.move()
            self.check_collisions()

    def check_collisions(self):
        head = self.snake.body[0]

        # 1. Boundary Grid Wall Collisions
        if head[0] < 0 or head[0] >= GRID_WIDTH or head[1] < 0 or head[1] >= GRID_HEIGHT:
            self.handle_game_over()
            return

        # 2. Obstacle Blocks Collisions
        if head in self.obstacles:
            self.handle_game_over()
            return

        # 3. Snake Self-Body Collisions (Unless Ghost Buff is active)
        if self.ghost_timer <= 0:
            if head in self.snake.body[1:]:
                self.handle_game_over()
                return

        # 4. Food Collection Collisions
        if head == self.food.position:
            SoundEffects.play_eat()
            
            # Formulate scored points payout calculations base
            added_points = 10 * self.level
            if self.multiplier_timer > 0:
                added_points *= 2

            self.score += added_points
            if self.score > self.high_score:
                self.high_score = self.score

            # Trigger explosion visuals drop
            fx_center_x = self.food.position[0] * GRID_SIZE + GRID_SIZE // 2
            fx_center_y = self.food.position[1] * GRID_SIZE + HUD_HEIGHT + GRID_SIZE // 2
            for _ in range(12):
                self.particles.append(Particle(fx_center_x, fx_center_y, COLOR_FOOD))

            self.floating_texts.append(
                FloatingText(fx_center_x, fx_center_y, f"+{added_points}", COLOR_GOLD, self.font_small)
            )

            # Instruct snake segments layout expansion pipelines
            self.snake.grow_pending += 1
            self.food_eaten_this_level += 1

            if self.food_eaten_this_level >= 5:
                self.handle_level_up()

            self.food.randomize_position(self.snake.body, self.obstacles)

            # Procedural roll chances to spawn Power-up Drop tokens
            if random.random() < 0.25 and not self.powerup:
                self.powerup = PowerUp(self.snake.body, self.obstacles, self.food.position)

        # 5. Power-up Items Collection Collisions
        if self.powerup and head == self.powerup.position:
            SoundEffects.play_powerup()
            pu_center_x = self.powerup.position[0] * GRID_SIZE + GRID_SIZE // 2
            pu_center_y = self.powerup.position[1] * GRID_SIZE + HUD_HEIGHT + GRID_SIZE // 2
            
            for _ in range(15):
                self.particles.append(Particle(pu_center_x, pu_center_y, self.powerup.color))

            if self.powerup.type == PowerUp.TYPE_GHOST:
                self.ghost_timer = 400
                self.floating_texts.append(FloatingText(pu_center_x, pu_center_y, "GHOST MODE", COLOR_BLUE, self.font_small))
            elif self.powerup.type == PowerUp.TYPE_MULTIPLIER:
                self.multiplier_timer = 400
                self.floating_texts.append(FloatingText(pu_center_x, pu_center_y, "2X MULTIPLIER", COLOR_GOLD, self.font_small))
            elif self.powerup.type == PowerUp.TYPE_SLOW:
                self.slow_timer = 400
                self.floating_texts.append(FloatingText(pu_center_x, pu_center_y, "SLO-MO TIME", COLOR_PURPLE, self.font_small))

            self.powerup = None

    def handle_game_over(self):
        SoundEffects.play_crash()
        self.trigger_shake(18)
        self.flash_alpha = 200
        self.state = STATE_GAMEOVER

    def draw_grid_environment(self, surface):
        # Draw background alternating grid chessboard matrix layout colors safely
        for gx in range(GRID_WIDTH):
            for gy in range(GRID_HEIGHT):
                rect = pygame.Rect(gx * GRID_SIZE, gy * GRID_SIZE + HUD_HEIGHT, GRID_SIZE, GRID_SIZE)
                color = COLOR_BG_DARK if (gx + gy) % 2 == 0 else COLOR_BG_LIGHT
                pygame.draw.rect(surface, color, rect)

    def draw_hud(self, surface):
        # Render clean black head header panel backdrop bounding boxes
        pygame.draw.rect(surface, (10, 15, 26), (0, 0, SCREEN_WIDTH, HUD_HEIGHT))
        pygame.draw.line(surface, COLOR_GRID_LINE, (0, HUD_HEIGHT - 1), (SCREEN_WIDTH, HUD_HEIGHT - 1), 2)

        # Build dynamic HUD texts
        val_score = self.font_small.render(f"SCORE: {self.score}", True, COLOR_WHITE)
        val_hi = self.font_small.render(f"HI-SCORE: {self.high_score}", True, COLOR_GOLD)
        val_len = self.font_small.render(f"LENGTH: {len(self.snake.body)}", True, COLOR_SNAKE_HD)
        val_lv = self.font_small.render(f"LEVEL: {self.level}", True, COLOR_WHITE)
        val_tm = self.font_small.render(f"TIME: {self.elapsed_seconds}s", True, COLOR_TEXT_MUTED)

        surface.blit(val_score, (25, 20))
        surface.blit(val_hi, (160, 20))
        surface.blit(val_len, (340, 20))
        surface.blit(val_lv, (500, 20))
        surface.blit(val_tm, (660, 20))

        # Render Active Buff Progress Bars Underneath HUD Layout Frame
        bar_y = HUD_HEIGHT - 4
        if self.ghost_timer > 0:
            pygame.draw.rect(surface, COLOR_BLUE, (0, bar_y, int(SCREEN_WIDTH * (self.ghost_timer / 400)), 4))
        elif self.multiplier_timer > 0:
            pygame.draw.rect(surface, COLOR_GOLD, (0, bar_y, int(SCREEN_WIDTH * (self.multiplier_timer / 400)), 4))
        elif self.slow_timer > 0:
            pygame.draw.rect(surface, COLOR_PURPLE, (0, bar_y, int(SCREEN_WIDTH * (self.slow_timer / 400)), 4))

    def draw_menus(self, surface):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        
        if self.state == STATE_MENU:
            overlay.fill((10, 15, 26, 240))
            title = self.font_large.render("NEON SNAKE ARCADE", True, COLOR_SNAKE_HD)
            overlay.blit(title, (SCREEN_WIDTH // 2 - title.get_width() // 2, 120))

            opt1_color = COLOR_GOLD if self.menu_selection == 0 else COLOR_WHITE
            opt2_color = COLOR_GOLD if self.menu_selection == 1 else COLOR_WHITE

            lbl_start = self.font_medium.render("START NEW GAME", True, opt1_color)
            lbl_inst  = self.font_medium.render("HOW TO PLAY", True, opt2_color)

            overlay.blit(lbl_start, (SCREEN_WIDTH // 2 - lbl_start.get_width() // 2, 280))
            overlay.blit(lbl_inst, (SCREEN_WIDTH // 2 - lbl_inst.get_width() // 2, 350))

            foot = self.font_small.render("Use W/S or UP/DOWN Arrow Keys - Press ENTER to Confirm", True, COLOR_TEXT_MUTED)
            overlay.blit(foot, (SCREEN_WIDTH // 2 - foot.get_width() // 2, SCREEN_HEIGHT - 60))

        elif self.state == STATE_INSTRUCTIONS:
            overlay.fill((10, 15, 26, 250))
            title = self.font_large.render("HOW TO PLAY", True, COLOR_GOLD)
            overlay.blit(title, (SCREEN_WIDTH // 2 - title.get_width() // 2, 80))

            rules = [
                "• Use W, A, S, D or ARROW KEYS to control snake direction.",
                "• Eat Red Apples to increase your body size and score.",
                "• Collecting powerup gems gives temporary buff skills traits.",
                "• Blue Gem = Ghost Mode (Safe to pass through your own body tail)",
                "• Gold Gem = 2X Multiplier points payouts metrics",
                "• Purple Gem = Slo-Mo Time speed factor inhibitors adjustments",
                "• Avoid crushing into Grey Grid Blocks and Outer Border Walls.",
                "• Level climbs every 5 apples eaten, accelerating system speed mechanics."
            ]
            for idx, r in enumerate(rules):
                r_surf = self.font_small.render(r, True, COLOR_WHITE)
                overlay.blit(r_surf, (80, 200 + idx * 32))

            foot = self.font_medium.render("Press ESC or ENTER to return to Main Menu", True, COLOR_SNAKE_HD)
            overlay.blit(foot, (SCREEN_WIDTH // 2 - foot.get_width() // 2, SCREEN_HEIGHT - 100))

        elif self.state == STATE_PAUSED:
            overlay.fill((0, 0, 0, 150))
            txt = self.font_large.render("GAME PAUSED", True, COLOR_WHITE)
            sub = self.font_medium.render("Press 'P' or ENTER to Resume Grid Run", True, COLOR_GOLD)
            overlay.blit(txt, (SCREEN_WIDTH // 2 - txt.get_width() // 2, SCREEN_HEIGHT // 2 - 40))
            overlay.blit(sub, (SCREEN_WIDTH // 2 - sub.get_width() // 2, SCREEN_HEIGHT // 2 + 30))

        elif self.state == STATE_GAMEOVER:
            overlay.fill((40, 10, 10, 230))
            txt = self.font_large.render("SNAKE CRASHED! GAME OVER", True, COLOR_FOOD)
            score_lbl = self.font_medium.render(f"Final Score: {self.score}   |   Reaching Level: {self.level}", True, COLOR_WHITE)
            sub = self.font_medium.render("Press 'R' to Restart Run  -  Press 'ESC' for Menu", True, COLOR_GOLD)
            
            overlay.blit(txt, (SCREEN_WIDTH // 2 - txt.get_width() // 2, SCREEN_HEIGHT // 2 - 60))
            overlay.blit(score_lbl, (SCREEN_WIDTH // 2 - score_lbl.get_width() // 2, SCREEN_HEIGHT // 2 + 10))
            overlay.blit(sub, (SCREEN_WIDTH // 2 - sub.get_width() // 2, SCREEN_HEIGHT // 2 + 70))

        surface.blit(overlay, (0, 0))

    def run(self):
        while True:
            self.process_events()
            self.update()

            # Implement screen shake camera offsets
            ox = 0; oy = 0
            if self.screen_shake > 0:
                ox = random.randint(-self.screen_shake, self.screen_shake)
                oy = random.randint(-self.screen_shake, self.screen_shake)
                self.screen_shake = max(0, self.screen_shake - 1)

            # Composite pipeline draw stages down to context target surface
            render_surf = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
            self.draw_grid_environment(render_surf)
            
            # Draw Static Obstacles Map Array Blocks
            for obs in self.obstacles:
                o_rect = pygame.Rect(obs[0] * GRID_SIZE + 1, obs[1] * GRID_SIZE + HUD_HEIGHT + 1, GRID_SIZE - 2, GRID_SIZE - 2)
                pygame.draw.rect(render_surf, COLOR_OBSTACLE, o_rect, border_radius=3)
                pygame.draw.rect(render_surf, COLOR_WHITE, o_rect, 1)

            # Draw Item Tokens
            self.food.draw(render_surf)
            if self.powerup:
                self.powerup.draw(render_surf)

            # Draw Snake Player Structure
            ghost_active = self.ghost_timer > 0
            self.snake.draw(render_surf, 0, ghost_active)

            # Update particle engine overlays
            for p in self.particles:
                p.draw(render_surf)

            for ft in self.floating_texts:
                ft.draw(render_surf)

            # Draw top dashboard frame overlay panel
            self.draw_hud(render_surf)

            # Blend screen full menus systems filters overlay layer
            if self.state != STATE_PLAYING:
                self.draw_menus(render_surf)

            # Blend Full Screen Damage Flashes Overlays
            if self.flash_alpha > 0:
                flash_surf = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
                flash_surf.fill((255, 255, 255))
                flash_surf.set_alpha(self.flash_alpha)
                render_surf.blit(flash_surf, (0,0))

            # Final rendering flip blit pass outputs to frame display port
            self.screen.fill(COLOR_BG_DARK)
            self.screen.blit(render_surf, (ox, oy))

            pygame.display.flip()
            self.clock.tick(FPS)

if __name__ == "__main__":
    game = Game()
    game.run()