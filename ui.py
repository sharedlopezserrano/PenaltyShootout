import pygame


def draw_text(screen, text, font, color, pos, align="center"):
    """Draws text on a position. align can be "center", "left" or "right"."""
    image = font.render(text, True, color)
    rect = image.get_rect()
    if align == "left":
        rect.midleft = pos
    elif align == "right":
        rect.midright = pos
    else:
        rect.center = pos
    screen.blit(image, rect)


def format_time(seconds):
    """Turns seconds into text like 1:05.32 (minutes:seconds.hundredths)."""
    minutes = int(seconds // 60)
    rest = seconds - minutes * 60
    return f"{minutes}:{rest:05.2f}"


class Button:
    """A simple clickable button (used for START, NEXT LEVEL and PLAY AGAIN)."""

    def __init__(self, text, center, size=(240, 60)):
        self.text = text
        self.rect = pygame.Rect(0, 0, size[0], size[1])
        self.rect.center = center
        self.font = pygame.font.Font(None, 40)

    def draw(self, screen):
        # The button changes color when the mouse is over it
        hovering = self.rect.collidepoint(pygame.mouse.get_pos())
        color = (255, 200, 0) if hovering else (235, 235, 235)

        pygame.draw.rect(screen, color, self.rect, border_radius=10)
        pygame.draw.rect(screen, (30, 30, 30), self.rect, 3, border_radius=10)
        draw_text(screen, self.text, self.font, (30, 30, 30), self.rect.center)

    def is_clicked(self, event):
        """True if this event is a left click on the button."""
        return (event.type == pygame.MOUSEBUTTONDOWN
                and event.button == 1
                and self.rect.collidepoint(event.pos))
