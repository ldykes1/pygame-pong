import pygame
import random
import math
from pathlib import Path

screen_width = 1280
screen_height = 720
colour_theme = "white"
game_speed = 15
BASE_DIR = Path(__file__).resolve().parent.parent
FONT_PATH = BASE_DIR / "assets" / "fonts" / "press_start_2p.ttf"

pygame.init()
screen = pygame.display.set_mode((screen_width, screen_height))
pygame.display.set_caption("Pong Replica")
clock = pygame.time.Clock()

class Player():
    def __init__(self, side: str) -> None:
        self.pad = 20
        self.score = 0
        self.surface = pygame.Surface((10, 130))
        self.surface.fill(colour_theme)
        self.side = side
        if self.side == "left":
            self.rect = self.surface.get_rect(midleft=(0 + self.pad, screen_height / 2))
        elif self.side == "right":
            self.rect = self.surface.get_rect(midright=(screen_width - self.pad, screen_height / 2))

    def move(self, up: bool = False, down: bool = False) -> None:
        if up == True:
            self.rect.y -= game_speed
        if down == True:
            self.rect.y += game_speed
        if self.rect.bottom > screen_height:
            self.rect.bottom = screen_height
        if self.rect.top < 0:
            self.rect.top = 0

    def add_point(self) -> None:
        self.score += 1

    def reset(self) -> None:
        if self.side == "left":
            self.rect = self.surface.get_rect(midleft=(0 + self.pad, screen_height / 2))
        elif self.side == "right":
            self.rect = self.surface.get_rect(midright=(screen_width - self.pad, screen_height / 2))

class Ball():
    def __init__(self) -> None:
        self.velocity = pygame.Vector2(0, 0)
        self.surface = pygame.Surface((20, 20))
        self.surface.fill(colour_theme)
        self.rect = self.surface.get_rect(center=(screen_width / 2, screen_height / 2))
        self.pos = pygame.Vector2(screen_width / 2, screen_height / 2)

    def set_velocity(self, angle: float) -> None:
        self.velocity = pygame.Vector2(game_speed * math.cos(angle), game_speed * math.sin(angle))

    def move(self, player_rects: list) -> None:
        self.pos.x += self.velocity.x
        self.rect.centerx = self.pos.x
        hit_bat = self.rect.collideobjects(player_rects)
        if hit_bat:
            if self.velocity.x > 0:
                self.rect.right = hit_bat.left
            else:
                self.rect.left = hit_bat.right

            self.pos.x = self.rect.centerx
            self.velocity.x *= -1

        self.pos.y += self.velocity.y
        self.rect.centery = self.pos.y
        hit_bat = self.rect.collideobjects(player_rects)
        if hit_bat:
            if self.velocity.y > 0:
                self.rect.bottom = hit_bat.top
            else:
                self.rect.top = hit_bat.bottom

            self.pos.y = self.rect.centery
            self.velocity.y *= -1

        if self.rect.top < 0:
            self.rect.top = 0 
            self.pos.y = self.rect.centery
            self.velocity.y *= -1
        elif self.rect.bottom > screen_height:
            self.rect.bottom = screen_height 
            self.pos.y = self.rect.centery
            self.velocity.y *= -1

    def reset(self) -> None:
        self.pos = pygame.Vector2(screen_width / 2, screen_height / 2)
        self.rect.center = self.pos
        ball_angle = math.radians(random.choice([0, 180]) + random.randrange(-60,60))
        self.set_velocity(ball_angle)

class Scoreboard():
    def __init__(self) -> None:
        self.text = "0 : 0"
        self.font = pygame.font.Font(FONT_PATH, 32)
        self.surface = self.font.render(self.text, False, colour_theme)
        self.rect = self.surface.get_rect(center=(screen_width / 2, 40))

    def update(self, text: str) -> None:
        self.text = text
        self.surface = self.font.render(self.text, False, colour_theme)
        self.rect = self.surface.get_rect(center=(screen_width / 2, 40))

    def reset(self) -> None:
        self.text = "0 : 0"
        self.surface = self.font.render(self.text, False, colour_theme)
        self.rect = self.surface.get_rect(center=(screen_width / 2, 40))
        

player_one = Player(side="left")
player_two = Player(side="right")
ball = Ball()
scoreboard = Scoreboard()

def fill_screen() -> None:
    """
    This function fills the screen with black pixels
    and 'blits' (draws) each surface onto the screen.
    """
    screen.fill("black")
    screen.blit(player_one.surface, player_one.rect)
    screen.blit(player_two.surface, player_two.rect)
    screen.blit(ball.surface, ball.rect)
    screen.blit(scoreboard.surface, scoreboard.rect)

running = True
reset = True
game_over = False
dt = 0
while running:

    dt += clock.tick(60)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    keys = pygame.key.get_pressed()

    if game_over:
        end_text_surface = font.render("GAME OVER! PRESS ENTER TO PLAY AGAIN", False, colour_theme)
        end_text_rect = end_text_surface.get_rect(center=(screen_width / 2, screen_height - 50))
        scoreboard.reset()
        screen.fill("black")
        screen.blit(end_text_surface, end_text_rect)

        if keys[pygame.K_RETURN]:
            game_over = False
            reset = True

    if reset:
        ball.reset()
        player_one.reset()
        player_two.reset()
        fill_screen()

        font = pygame.font.Font(FONT_PATH, 20)
        instruction_surface = font.render("PRESS ENTER TO START", False, colour_theme)
        instruction_rect = instruction_surface.get_rect(center=(screen_width / 2, screen_height - 50))

        if int(dt / 1000) % 2 == 0:
            screen.blit(instruction_surface, instruction_rect)

        if keys[pygame.K_RETURN]:
            reset = False
    else:

        fill_screen()

        ball.move([player_one.rect, player_two.rect])

        if keys[pygame.K_w]:
            player_one.move(up=True)
        if keys[pygame.K_s]:
            player_one.move(down=True)
        if keys[pygame.K_UP]:
            player_two.move(up=True)
        if keys[pygame.K_DOWN]:
            player_two.move(down=True)

        if ball.rect.left < 0:
            player_two.add_point()
            reset = True
        if ball.rect.right > screen_width:
            player_one.add_point()
            reset = True

        if player_one.score >= 10 or player_two.score >= 10:
            game_over = True
            reset = False

        scoreboard.update(f'{player_one.score} : {player_two.score}')

    pygame.display.update()

pygame.quit()