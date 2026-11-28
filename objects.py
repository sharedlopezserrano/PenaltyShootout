import os
import random
import pygame

# Folder of this file: the images are found even if the game is started from another folder
FOLDER = os.path.dirname(os.path.abspath(__file__))


class Ball(pygame.sprite.Sprite):
    """The football. It flies in a straight line from the penalty spot to the target."""

    SIZE = 56

    def __init__(self, start_pos):
        super().__init__()
        self.start_pos = pygame.Vector2(start_pos)
        self.pos = pygame.Vector2(start_pos)
        self.target = pygame.Vector2(start_pos)
        self.speed = 800  # pixels per second
        self.moving = False
        self.image = self._load_image()
        self.mask = pygame.mask.from_surface(self.image)  # exact shape, used for collisions
        self.rect = self.image.get_rect(center=start_pos)

    def _load_image(self):
        """Uses ball.png if it exists, otherwise draws a simple ball."""
        try:
            image = pygame.image.load(os.path.join(FOLDER, "ball.png")).convert_alpha()
            return pygame.transform.smoothscale(image, (self.SIZE, self.SIZE))
        except (FileNotFoundError, pygame.error):
            image = pygame.Surface((self.SIZE, self.SIZE), pygame.SRCALPHA)
            center = self.SIZE // 2
            pygame.draw.circle(image, (255, 255, 255), (center, center), center)
            pygame.draw.circle(image, (0, 0, 0), (center, center), center, 3)
            pygame.draw.circle(image, (0, 0, 0), (center, center), center // 3)
            return image

    def shoot(self, target):
        self.target = pygame.Vector2(target)
        self.moving = True

    def reset(self):
        self.pos = pygame.Vector2(self.start_pos)
        self.rect.center = (round(self.pos.x), round(self.pos.y))
        self.moving = False

    def update(self, delta_time):
        """Moves the ball. Returns True in the frame when it reaches the target."""
        if not self.moving:
            return False

        direction = self.target - self.pos
        distance = direction.length()
        step = self.speed * delta_time

        if distance <= step:
            self.pos = pygame.Vector2(self.target)
            self.moving = False
            arrived = True
        else:
            self.pos += direction.normalize() * step
            arrived = False

        self.rect.center = (round(self.pos.x), round(self.pos.y))
        return arrived


class Goalkeeper(pygame.sprite.Sprite):
    """The goalkeeper (goalkeeper.png). He moves left and right inside the goal."""

    HEIGHT = 175  # the width is calculated to keep the image proportions

    def __init__(self, goal_rect):
        super().__init__()
        self.goal = goal_rect
        self.speed = 150  # pixels per second (changes with the level)
        self.image = self._load_image()
        self.mask = pygame.mask.from_surface(self.image)  # exact shape, used for collisions
        self.width = self.image.get_width()
        self.rect = self.image.get_rect()
        self.reset()

    def _load_image(self):
        """Uses goalkeeper.png if it exists, otherwise draws a simple goalkeeper."""
        try:
            image = pygame.image.load(os.path.join(FOLDER, "goalkeeper.png")).convert_alpha()
            image = image.subsurface(image.get_bounding_rect(min_alpha=10)).copy()  # cut empty borders
            width = round(image.get_width() * self.HEIGHT / image.get_height())
            return pygame.transform.smoothscale(image, (width, self.HEIGHT))
        except (FileNotFoundError, pygame.error):
            return self._draw_simple_keeper()

    def _draw_simple_keeper(self):
        image = pygame.Surface((70, 110), pygame.SRCALPHA)
        pygame.draw.rect(image, (20, 20, 20), (22, 85, 12, 25))   # left leg
        pygame.draw.rect(image, (20, 20, 20), (38, 85, 12, 25))   # right leg
        pygame.draw.rect(image, (30, 80, 200), (15, 34, 40, 55))  # body
        pygame.draw.rect(image, (30, 80, 200), (4, 38, 12, 30))   # left arm
        pygame.draw.rect(image, (30, 80, 200), (54, 38, 12, 30))  # right arm
        pygame.draw.circle(image, (255, 220, 0), (8, 70), 8)      # left glove
        pygame.draw.circle(image, (255, 220, 0), (62, 70), 8)     # right glove
        pygame.draw.circle(image, (240, 200, 160), (35, 18), 15)  # head
        width = round(70 * self.HEIGHT / 110)
        return pygame.transform.smoothscale(image, (width, self.HEIGHT))

    def reset(self):
        """Puts the keeper in the middle of the goal."""
        self.x = float(self.goal.centerx - self.width / 2)
        self.rect.midbottom = (self.goal.centerx, self.goal.bottom)
        self.direction = random.choice([-1, 1])
        self.turn_timer = random.uniform(0.8, 2.0)

    def set_speed(self, speed):
        self.speed = speed

    def update(self, delta_time):
        self.x += self.direction * self.speed * delta_time

        # Bounce on the goal posts
        if self.x <= self.goal.left:
            self.x = self.goal.left
            self.direction = 1
        elif self.x + self.width >= self.goal.right:
            self.x = self.goal.right - self.width
            self.direction = -1

        # Sometimes change direction, so the player can't predict him
        self.turn_timer -= delta_time
        if self.turn_timer <= 0:
            self.direction *= -1
            self.turn_timer = random.uniform(0.8, 2.0)

        self.rect.x = round(self.x)


class Sounds:
    """Loads and plays the sound effects. If a file is missing, that sound is just skipped."""

    # sound name -> possible file names (in the same folder as the code)
    FILES = {
        "goal": ["goalsound.mp3"],         # when you score a goal
        "catch": ["catch.mp3"],            # when the goalkeeper catches the ball
        "whistle": ["wistle.mp3", "whistle.mp3"],  # when a level starts
        "lose": ["lose.mp3"],              # when you fail a level
        "win": ["win.mp3"],                # when you pass a level
        "victory": ["victory.mp3"],        # when you win ALL the levels
    }

    def __init__(self):
        self.sounds = {}
        for name, filenames in self.FILES.items():
            for filename in filenames:
                try:
                    self.sounds[name] = pygame.mixer.Sound(os.path.join(FOLDER, filename))
                    break
                except (FileNotFoundError, pygame.error):
                    pass  # file missing or no audio device: the game continues without it
        pygame.mixer.music.load(os.path.join(FOLDER, "game.mp3"))

    def play_music(self):
        pygame.mixer.music.play(-1)

    def stop_music(self):
        pygame.mixer.music.stop()

    def play(self, name):
        sound = self.sounds.get(name)
        if sound is None and name == "victory":
            sound = self.sounds.get("win")  # no victory.mp3? use the level win sound
        if sound is not None:
            sound.play()


class Leaderboard:
    """Saves the best times and player names in a text file. Lower time = better.

    File format (one line per entry):  name,seconds
    """

    def __init__(self, filename="leaderboard.txt", max_entries=5):
        # The file is saved in the same folder as the game code
        folder = os.path.dirname(os.path.abspath(__file__))
        self.path = os.path.join(folder, filename)
        self.max_entries = max_entries
        self.entries = []  # list of (seconds, name)
        self.load()

    def load(self):
        """READS the file. If it doesn't exist yet, the leaderboard is empty."""
        self.entries = []
        try:
            with open(self.path, "r") as file:
                for line in file:
                    line = line.strip()
                    # Names can't have commas, so split from the right
                    name, _, seconds = line.rpartition(",")
                    try:
                        self.entries.append((float(seconds), name or "Player"))
                    except ValueError:
                        pass  # skip wrong lines
        except FileNotFoundError:
            pass
        self.entries.sort()
        self.entries = self.entries[:self.max_entries]

    def save(self):
        """WRITES the entries to the file, one per line."""
        with open(self.path, "w") as file:
            for seconds, name in self.entries:
                file.write(f"{name},{seconds:.2f}\n")

    def add(self, seconds, name):
        """Adds a new time. Returns its position (1 = best) or None if it is not in the top."""
        entry = (round(seconds, 2), name.replace(",", ""))
        self.entries.append(entry)
        self.entries.sort()
        self.entries = self.entries[:self.max_entries]
        self.save()

        if entry in self.entries:
            return self.entries.index(entry) + 1
        return None

    def best(self):
        """Best entry as (seconds, name), or None if there are no times yet."""
        return self.entries[0] if self.entries else None
