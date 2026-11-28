import pygame
from objects import Ball, Goalkeeper, Leaderboard, Sounds
from ui import Button, draw_text, format_time

# ---------- Settings ----------
WIDTH, HEIGHT = 800, 600
GOAL = pygame.Rect(130, 95, 540, 225)    # x, y, width, height
SPOT = (400, 510)                        # penalty spot (where the ball starts)
AIM_LIMIT = SPOT[1] - 90                 # you can only shoot by clicking above this line
SHOTS_PER_LEVEL = 5
MAX_LEVEL = 5
MAX_NAME_LENGTH = 12

GREEN = (34, 139, 34)
DARK_GREEN = (28, 125, 28)
WHITE = (255, 255, 255)
YELLOW = (255, 220, 0)
RED = (220, 40, 40)


class Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("Penalty Shootout")
        self.clock = pygame.time.Clock()
        self.running = True

        # Fonts
        self.font = pygame.font.Font(None, 32)
        self.credit_font = pygame.font.Font(None, 24)
        self.big_font = pygame.font.Font(None, 80)
        self.medium_font = pygame.font.Font(None, 48)

        # Game objects (sprites)
        self.ball = Ball(SPOT)
        self.keeper = Goalkeeper(GOAL)
        self.all_sprites = pygame.sprite.Group(self.keeper, self.ball)

        # Sound effects
        self.sounds = Sounds()
        self.sounds.play_music()

        # Leaderboard (best times saved in a file)
        self.leaderboard = Leaderboard()
        self.player_name = ""

        # Buttons
        self.ok_button = Button("OK", (400, 420), size=(160, 60))
        self.start_button = Button("START", (400, 440))
        self.next_button = Button("NEXT LEVEL", (400, 440))
        self.retry_button = Button("TRY AGAIN", (400, 440))
        self.play_again_button = Button("PLAY AGAIN", (260, 500))
        self.menu_button = Button("MAIN MENU", (540, 500))

        # Dark layer used behind the menus
        self.shade = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        self.shade.fill((0, 0, 0, 170))

        # States: "name_entry", "menu", "playing", "level_complete", "game_over", "victory"
        self.state = "name_entry"  # the game starts by asking the player's name
        self.new_game()

    # ---------- Game logic ----------
    @property
    def goals_needed(self):
        """Goals needed to pass the level (level 1 = 2 goals, level 2 = 3 ...)."""
        return min(1 + self.level, SHOTS_PER_LEVEL)

    def new_game(self):
        self.level = 1
        self.total_time = 0.0    # seconds to finish ALL the levels
        self.final_rank = None   # position in the leaderboard after winning
        self.setup_level()

    def setup_level(self):
        self.goals = 0
        self.shots = 0
        self.message = ""
        self.message_timer = 0
        self.keeper.set_speed(180 + 80 * self.level)  # higher level = faster keeper
        self.keeper.reset()
        self.ball.reset()

    def resolve_shot(self):
        """Called when the ball arrives at its target: goal, saved or miss?"""
        if pygame.sprite.collide_mask(self.ball, self.keeper):  # exact shapes touch
            self.message = "SAVED!"
            self.sounds.play("catch")
        elif GOAL.collidepoint(self.ball.rect.center):
            self.goals += 1
            self.message = "GOAL!"
            self.sounds.play("goal")
        else:
            self.message = "MISS!"
        self.message_timer = 1.0

    def end_of_shot(self):
        """After the message, reset the ball and check if the level is over."""
        self.ball.reset()
        self.message = ""

        if self.goals >= self.goals_needed:
            if self.level == MAX_LEVEL:
                # Won the whole game: save the time in the leaderboard
                self.final_rank = self.leaderboard.add(self.total_time, self.player_name)
                self.state = "victory"
                self.sounds.play("victory")  # won ALL the levels
            else:
                self.state = "level_complete"
                self.sounds.play("win")      # passed one level
        elif self.shots >= SHOTS_PER_LEVEL:
            self.state = "game_over"
            self.sounds.play("lose")

    def start_playing(self):
        """Starts (or restarts) a level: the referee whistle sounds."""
        self.state = "playing"
        self.sounds.stop_music()
        self.sounds.play("whistle")

    def can_shoot(self):
        return not self.ball.moving and self.message_timer <= 0

    # ---------- Events (keyboard and mouse) ----------
    def is_confirm_key(self, event):
        return event.type == pygame.KEYDOWN and event.key in (pygame.K_RETURN, pygame.K_SPACE)

    def handle_name_input(self, event):
        """Typing the player name: letters, numbers, space, _ and -."""
        pressed_enter = event.type == pygame.KEYDOWN and event.key in (pygame.K_RETURN, pygame.K_KP_ENTER)

        if self.ok_button.is_clicked(event) or pressed_enter:
            self.player_name = self.player_name.strip() or "Player"
            self.state = "menu"
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_BACKSPACE:
                self.player_name = self.player_name[:-1]
            elif (len(self.player_name) < MAX_NAME_LENGTH and event.unicode
                  and (event.unicode.isalnum() or event.unicode in " _-")):
                self.player_name += event.unicode

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                self.running = False

            elif self.state == "name_entry":
                self.handle_name_input(event)

            elif self.state == "menu":
                if self.start_button.is_clicked(event) or self.is_confirm_key(event):
                    self.new_game()
                    self.start_playing()

            elif self.state == "playing":
                # Click above the penalty spot to shoot there
                if (event.type == pygame.MOUSEBUTTONDOWN and event.button == 1
                        and self.can_shoot() and event.pos[1] < AIM_LIMIT):
                    self.ball.shoot(event.pos)
                    self.shots += 1

            elif self.state == "level_complete":
                if self.next_button.is_clicked(event) or self.is_confirm_key(event):
                    self.level += 1
                    self.setup_level()
                    self.start_playing()

            elif self.state == "game_over":
                # Failed: restart the SAME level (not the whole game)
                if self.retry_button.is_clicked(event) or self.is_confirm_key(event):
                    self.setup_level()
                    self.start_playing()

            elif self.state == "victory":
                if self.play_again_button.is_clicked(event) or self.is_confirm_key(event):
                    self.new_game()
                    self.start_playing()
                elif self.menu_button.is_clicked(event):
                    self.state = "menu"
                    self.sounds.play_music()

    # ---------- Update ----------
    def update(self, delta_time):
        if self.state != "playing":
            return

        self.total_time += delta_time  # the clock only runs while playing
        # The keeper stops while the result is shown (so a catch looks real)
        if self.message_timer <= 0:
            self.keeper.update(delta_time)

        if self.ball.update(delta_time):
            self.resolve_shot()

        if self.message_timer > 0:
            self.message_timer -= delta_time
            if self.message_timer <= 0:
                self.end_of_shot()

    # ---------- Drawing ----------
    def draw_field(self):
        self.screen.fill(GREEN)
        for y in range(0, HEIGHT, 100):  # grass stripes
            pygame.draw.rect(self.screen, DARK_GREEN, (0, y, WIDTH, 50))

        # Penalty area, goal line and penalty spot
        pygame.draw.rect(self.screen, WHITE, (90, GOAL.bottom, 620, 210), 3)
        pygame.draw.line(self.screen, WHITE, (0, GOAL.bottom), (WIDTH, GOAL.bottom), 3)
        pygame.draw.circle(self.screen, WHITE, (SPOT[0], SPOT[1] + 35), 6)

        # Goal: net and posts
        pygame.draw.rect(self.screen, (200, 200, 200), GOAL)
        for x in range(GOAL.left, GOAL.right, 25):
            pygame.draw.line(self.screen, (150, 150, 150), (x, GOAL.top), (x, GOAL.bottom))
        for y in range(GOAL.top, GOAL.bottom, 25):
            pygame.draw.line(self.screen, (150, 150, 150), (GOAL.left, y), (GOAL.right, y))
        pygame.draw.rect(self.screen, WHITE, GOAL, 8)

    def draw_hud(self):
        draw_text(self.screen, f"Level {self.level}", self.font, WHITE, (90, 30))
        draw_text(self.screen, f"Goals: {self.goals}/{self.goals_needed}", self.font, WHITE, (400, 30))
        draw_text(self.screen, f"Shots: {self.shots}/{SHOTS_PER_LEVEL}", self.font, WHITE, (710, 30))
        draw_text(self.screen, f"Time: {format_time(self.total_time)}", self.font, YELLOW, (400, 65))

    def draw_credit(self):
        draw_text(self.screen, "Made by: Shared Lopez", self.credit_font, WHITE,
                  (WIDTH - 12, HEIGHT - 12), align="right")

    def draw_name_screen(self):
        self.screen.blit(self.shade, (0, 0))
        draw_text(self.screen, "PENALTY SHOOTOUT", self.big_font, YELLOW, (400, 160))
        draw_text(self.screen, "Enter your name:", self.medium_font, WHITE, (400, 260))

        box = pygame.Rect(250, 300, 300, 55)
        pygame.draw.rect(self.screen, WHITE, box, border_radius=8)
        pygame.draw.rect(self.screen, (30, 30, 30), box, 3, border_radius=8)
        cursor = "|" if (pygame.time.get_ticks() // 500) % 2 == 0 else ""  # blinking cursor
        draw_text(self.screen, self.player_name + cursor, self.medium_font, (30, 30, 30),
                  (box.left + 12, box.centery), align="left")

        self.ok_button.draw(self.screen)
        draw_text(self.screen, "or press ENTER", self.font, WHITE, (400, 540))
        self.draw_credit()

    def draw_menu_screen(self, title, subtitle, button):
        self.screen.blit(self.shade, (0, 0))
        draw_text(self.screen, title, self.big_font, YELLOW, (400, 320))
        draw_text(self.screen, subtitle, self.font, WHITE, (400, 375))
        button.draw(self.screen)
        draw_text(self.screen, "or press ENTER", self.font, WHITE, (400, 515))

    def draw_victory_screen(self):
        self.screen.blit(self.shade, (0, 0))
        draw_text(self.screen, "YOU WIN!", self.big_font, YELLOW, (400, 70))
        draw_text(self.screen, f"Your time: {format_time(self.total_time)}", self.medium_font, WHITE, (400, 135))

        if self.final_rank == 1:
            rank_text = "NEW RECORD!"
        elif self.final_rank is not None:
            rank_text = f"You are #{self.final_rank} in the leaderboard!"
        else:
            rank_text = "Not in the top 5 this time"
        draw_text(self.screen, rank_text, self.font, YELLOW, (400, 180))

        # Leaderboard: the current time is highlighted in yellow
        draw_text(self.screen, "TOP 5 TIMES", self.font, WHITE, (400, 235))
        for i, (seconds, name) in enumerate(self.leaderboard.entries):
            color = YELLOW if i + 1 == self.final_rank else WHITE
            y = 275 + i * 34
            draw_text(self.screen, f"{i + 1}. {name}", self.font, color, (230, y), align="left")
            draw_text(self.screen, format_time(seconds), self.font, color, (570, y), align="right")

        self.play_again_button.draw(self.screen)
        self.menu_button.draw(self.screen)

    def draw(self):
        self.draw_field()

        if self.state == "name_entry":
            self.draw_name_screen()
            return

        # The menu and the victory screen are drawn over the empty field
        if self.state not in ("menu", "victory"):
            self.all_sprites.draw(self.screen)

        if self.state == "victory":
            self.draw_victory_screen()
            return

        if self.state == "menu":
            self.draw_menu_screen("PENALTY SHOOTOUT", "Click inside the goal to shoot!", self.start_button)
            best = self.leaderboard.best()
            if best is not None:
                best_seconds, best_name = best
                draw_text(self.screen, f"Best time: {format_time(best_seconds)} ({best_name})", self.medium_font, YELLOW, (400, 60))
            draw_text(self.screen, f"Player: {self.player_name}", self.font, WHITE, (400, 110))
            self.draw_credit()
            return

        self.draw_hud()

        if self.state == "playing":
            # Aim cursor
            mouse_x, mouse_y = pygame.mouse.get_pos()
            if self.can_shoot() and mouse_y < AIM_LIMIT:
                pygame.draw.circle(self.screen, RED, (mouse_x, mouse_y), 16, 2)
                pygame.draw.line(self.screen, RED, (mouse_x - 22, mouse_y), (mouse_x + 22, mouse_y), 2)
                pygame.draw.line(self.screen, RED, (mouse_x, mouse_y - 22), (mouse_x, mouse_y + 22), 2)
            if self.message:
                draw_text(self.screen, self.message, self.big_font, YELLOW, (400, 420))

        elif self.state == "level_complete":
            self.draw_menu_screen(f"LEVEL {self.level} COMPLETE!", "The goalkeeper will be faster...", self.next_button)
        elif self.state == "game_over":
            self.draw_menu_screen("LEVEL FAILED", f"You scored {self.goals} of {self.goals_needed} goals. Try level {self.level} again!", self.retry_button)

    # ---------- Main loop ----------
    def run(self):
        delta_time = 0.016
        while self.running:
            self.handle_events()
            self.update(delta_time)
            self.draw()
            pygame.display.flip()

            delta_time = self.clock.tick(60) / 1000
            delta_time = max(0.001, min(0.1, delta_time))

        pygame.quit()


if __name__ == "__main__":
    Game().run()
