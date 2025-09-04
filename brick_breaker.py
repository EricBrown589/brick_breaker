"""A Brick Breaker game with power-ups made using the Pygame library."""
import sys
import random
import pygame

# --- Constants ---
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
PADDLE_WIDTH = 100
PADDLE_HEIGHT = 20
BALL_RADIUS = 10
BRICK_WIDTH = 75
BRICK_HEIGHT = 30
PADDLE_SPEED = 10
BALL_SPEED_X = 5
BALL_SPEED_Y = -5
LIVES = 3
POWERUP_SIZE = 20
POWERUP_SPEED = 3
LASER_SPEED = 10
LASER_WIDTH = 5
LASER_HEIGHT = 15
# --- Laser Balancing Constants ---
LASER_COOLDOWN = 300  # Milliseconds between shots
MAX_ONSCREEN_LASERS = 4  # Max number of lasers on screen at once

# --- Power-up Timers (in milliseconds) ---
POWERUP_DURATION = 10000  # 10 seconds

# --- Colors ---
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)
ORANGE = (255, 165, 0)
YELLOW = (255, 255, 0)
CYAN = (0, 255, 255)
MAGENTA = (255, 0, 255)
PURPLE = (128, 0, 128)

# --- Pygame Initialization ---
pygame.init()
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Brick Breaker")
clock = pygame.time.Clock()
font = pygame.font.Font(None, 36)


class Paddle:
    """Represents the player's paddle."""

    def __init__(self):
        """Initialize the paddle's attributes."""
        self.width = PADDLE_WIDTH
        self.rect = pygame.Rect(
            (SCREEN_WIDTH - self.width) // 2,
            SCREEN_HEIGHT - PADDLE_HEIGHT - 10,
            self.width,
            PADDLE_HEIGHT
        )
        self.speed = 0
        self.lasers_active = False
        self.laser_timer = 0
        self.last_shot_time = 0
        self.reset()  # Call reset to ensure a clean state

    def reset(self):
        """Reset the paddle to its default state."""
        self.width = PADDLE_WIDTH
        self.rect = pygame.Rect(
            (SCREEN_WIDTH - self.width) // 2,
            SCREEN_HEIGHT - PADDLE_HEIGHT - 10,
            self.width,
            PADDLE_HEIGHT
        )
        self.lasers_active = False
        self.laser_timer = 0
        self.last_shot_time = 0

    def move(self):
        """Move the paddle horizontally, keeping it within screen bounds."""
        self.rect.x += self.speed
        self.rect.left = max(self.rect.left, 0)
        self.rect.right = min(self.rect.right, SCREEN_WIDTH)

    def draw(self):
        """Draw the paddle on the screen."""
        color = RED if self.lasers_active else BLUE
        pygame.draw.rect(screen, color, self.rect)

    def set_wide(self, is_wide):
        """Activate or deactivate the wide paddle power-up."""
        center_x = self.rect.centerx
        self.width = PADDLE_WIDTH * 1.5 if is_wide else PADDLE_WIDTH
        self.rect.width = self.width
        self.rect.centerx = center_x


class Ball:
    """Represents a game ball."""

    def __init__(self, x, y, on_paddle=False):
        """Initialize the ball's attributes."""
        self.rect = pygame.Rect(x - BALL_RADIUS, y - BALL_RADIUS,
                                BALL_RADIUS * 2, BALL_RADIUS * 2)
        self.speed_x = 0
        self.speed_y = 0
        self.on_paddle = on_paddle
        self.is_superball = False
        self.superball_timer = 0

    def move(self):
        """Move the ball according to its speed."""
        if not self.on_paddle:
            self.rect.x += self.speed_x
            self.rect.y += self.speed_y

            if self.rect.left <= 0:
                self.speed_x *= -1
                self.rect.left = 0
            elif self.rect.right >= SCREEN_WIDTH:
                self.speed_x *= -1
                self.rect.right = SCREEN_WIDTH
            if self.rect.top <= 0:
                self.speed_y *= -1
                self.rect.top = 0

    def draw(self):
        """Draw the ball on the screen."""
        color = ORANGE if self.is_superball else WHITE
        pygame.draw.circle(screen, color, self.rect.center, BALL_RADIUS)

    def launch(self):
        """Launch the ball from the paddle."""
        if self.on_paddle:
            self.speed_x = random.choice([-BALL_SPEED_X, BALL_SPEED_X])
            self.speed_y = BALL_SPEED_Y
            self.on_paddle = False


class Brick:
    """Represents a single brick."""

    def __init__(self, x, y, color):
        """Initialize the brick's attributes."""
        self.rect = pygame.Rect(x, y, BRICK_WIDTH, BRICK_HEIGHT)
        self.color = color

    def draw(self):
        """Draw the brick on the screen."""
        pygame.draw.rect(screen, self.color, self.rect)


class PowerUp:
    """Represents a falling power-up."""

    def __init__(self, center_x, center_y):
        """Initialize the power-up's attributes."""
        powerup_types = ['wide_paddle', 'multi_ball', 'super_ball', 'lasers']
        self.type = random.choice(powerup_types)
        self.rect = pygame.Rect(center_x - POWERUP_SIZE // 2,
                                center_y - POWERUP_SIZE // 2,
                                POWERUP_SIZE, POWERUP_SIZE)

        # Assign color based on type for easy identification
        if self.type == 'wide_paddle':
            self.color = BLUE
        elif self.type == 'multi_ball':
            self.color = WHITE
        elif self.type == 'super_ball':
            self.color = ORANGE
        elif self.type == 'lasers':
            self.color = RED

    def move(self):
        """Move the power-up downwards."""
        self.rect.y += POWERUP_SPEED

    def draw(self):
        """Draw the power-up on the screen."""
        pygame.draw.rect(screen, self.color, self.rect)
        # Draw a letter to signify the power-up
        letter = self.type[0].upper()
        text_surf = font.render(letter, True, BLACK)
        text_rect = text_surf.get_rect(center=self.rect.center)
        screen.blit(text_surf, text_rect)


class Laser:
    """Represents a laser projectile fired from the paddle."""

    def __init__(self, x, y):
        """Initialize the laser's attributes."""
        self.rect = pygame.Rect(x - LASER_WIDTH // 2, y,
                                LASER_WIDTH, LASER_HEIGHT)

    def move(self):
        """Move the laser upwards."""
        self.rect.y -= LASER_SPEED

    def draw(self):
        """Draw the laser on the screen."""
        pygame.draw.rect(screen, RED, self.rect)


def create_bricks():
    """Create a randomized grid of bricks for a level."""
    bricks = []
    colors = [RED, ORANGE, YELLOW, GREEN, CYAN, PURPLE, MAGENTA, BLUE]

    # Randomize the number of rows
    num_rows = random.randint(4, 8)
    num_cols = 10
    brick_spacing = 5

    total_bricks_width = ((num_cols * BRICK_WIDTH) +
                          ((num_cols - 1) * brick_spacing))
    start_x = (SCREEN_WIDTH - total_bricks_width) // 2

    for row in range(num_rows):
        for col in range(num_cols):
            # Randomly decide whether to place a brick or leave a gap
            if random.random() > 0.2:  # 80% chance of placing a brick
                x = start_x + col * (BRICK_WIDTH + brick_spacing)
                y = row * (BRICK_HEIGHT + brick_spacing) + 50
                # Use modulo to cycle through colors
                brick = Brick(x, y, colors[row % len(colors)])
                bricks.append(brick)
    return bricks


def draw_text(text, x, y):
    """Render and draw text on the screen."""
    text_surface = font.render(text, True, WHITE)
    screen.blit(text_surface, (x, y))


def handle_input(paddle, balls, lasers):
    """Handle all player input events."""
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            return False  # Signal to exit the game loop

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_LEFT:
                paddle.speed = -PADDLE_SPEED
            if event.key == pygame.K_RIGHT:
                paddle.speed = PADDLE_SPEED
            if event.key == pygame.K_SPACE:
                launched = False
                for ball in balls:
                    if ball.on_paddle:
                        ball.launch()
                        launched = True
                if not launched and paddle.lasers_active:
                    current_time = pygame.time.get_ticks()
                    can_shoot = (current_time -
                                 paddle.last_shot_time > LASER_COOLDOWN)
                    not_max_lasers = len(lasers) <= MAX_ONSCREEN_LASERS - 2
                    if can_shoot and not_max_lasers:
                        lasers.append(
                            Laser(paddle.rect.left + 10, paddle.rect.top))
                        lasers.append(
                            Laser(paddle.rect.right - 10, paddle.rect.top))
                        paddle.last_shot_time = current_time
            if event.key == pygame.K_r:
                main()  # Restart the game

        if event.type == pygame.KEYUP:
            if event.key == pygame.K_LEFT and paddle.speed < 0:
                keys = pygame.key.get_pressed()
                if keys[pygame.K_RIGHT]:
                    paddle.speed = PADDLE_SPEED
                else:
                    paddle.speed = 0
            if event.key == pygame.K_RIGHT and paddle.speed > 0:
                keys = pygame.key.get_pressed()
                if keys[pygame.K_LEFT]:
                    paddle.speed = -PADDLE_SPEED
                else:
                    paddle.speed = 0
    return True  # Signal to continue the game loop


def update_game_state(paddle, balls, bricks, powerups, lasers, score, lives):
    """Update the state of all game objects and handle collisions."""
    current_time = pygame.time.get_ticks()
    game_over = False

    # Move objects
    paddle.move()
    for item in balls + powerups + lasers:
        item.move()

    # Update ball position if on paddle
    for ball in balls:
        if ball.on_paddle:
            ball.rect.centerx = paddle.rect.centerx
            ball.rect.bottom = paddle.rect.top

    # Remove off-screen powerups and lasers
    powerups[:] = [p for p in powerups if p.rect.top < SCREEN_HEIGHT]
    # --- FIX: Use a more descriptive variable name than 'l' ---
    lasers[:] = [laser for laser in lasers if laser.rect.bottom > 0]

    # Handle collisions
    score = handle_collisions(paddle, balls, bricks, powerups, lasers, score)

    # Deactivate expired power-ups
    if paddle.laser_timer and current_time > paddle.laser_timer:
        paddle.lasers_active = False
    for ball in balls:
        if ball.is_superball and current_time > ball.superball_timer:
            ball.is_superball = False

    # Check for lost life
    balls[:] = [b for b in balls if b.rect.top < SCREEN_HEIGHT]
    if not balls:
        lives -= 1
        if lives > 0:
            paddle.reset()
            # --- FIX: Break long line for readability ---
            balls.append(Ball(paddle.rect.centerx,
                              paddle.rect.top - BALL_RADIUS, on_paddle=True))
        else:
            game_over = True

    # Check for win condition
    if not bricks:
        game_over = True

    return score, lives, game_over


def handle_collisions(paddle, balls, bricks, powerups, lasers, score):
    """Check for and respond to all game collisions."""
    # Ball and Paddle
    for ball in balls:
        if ball.rect.colliderect(paddle.rect):
            ball.speed_y *= -1
            hit_pos = ((ball.rect.centerx - paddle.rect.centerx) /
                       (paddle.width / 2))
            ball.speed_x = hit_pos * BALL_SPEED_X

    # Ball and Bricks
    for ball in balls:
        for brick in bricks[:]:
            if ball.rect.colliderect(brick.rect):
                if not ball.is_superball:
                    ball.speed_y *= -1
                score += 10
                if random.random() < 0.2:
                    powerups.append(PowerUp(brick.rect.centerx,
                                            brick.rect.centery))
                bricks.remove(brick)
                break

    # Laser and Bricks
    for laser in lasers[:]:
        for brick in bricks[:]:
            if laser.rect.colliderect(brick.rect):
                score += 10
                if random.random() < 0.2:
                    powerups.append(PowerUp(brick.rect.centerx,
                                            brick.rect.centery))
                bricks.remove(brick)
                lasers.remove(laser)
                break

    # Power-up and Paddle
    for powerup in powerups[:]:
        if paddle.rect.colliderect(powerup.rect):
            activate_powerup(powerup.type, paddle, balls)
            powerups.remove(powerup)

    return score


def activate_powerup(powerup_type, paddle, balls):
    """Activate a specific power-up effect."""
    current_time = pygame.time.get_ticks()
    if powerup_type == 'wide_paddle':
        paddle.set_wide(True)
    elif powerup_type == 'multi_ball':
        new_ball1 = Ball(paddle.rect.centerx, paddle.rect.top - BALL_RADIUS)
        new_ball1.speed_x = BALL_SPEED_X
        new_ball1.speed_y = BALL_SPEED_Y
        new_ball2 = Ball(paddle.rect.centerx, paddle.rect.top - BALL_RADIUS)
        new_ball2.speed_x = -BALL_SPEED_X
        new_ball2.speed_y = BALL_SPEED_Y
        balls.extend([new_ball1, new_ball2])
    elif powerup_type == 'super_ball':
        for ball in balls:
            ball.is_superball = True
            ball.superball_timer = current_time + POWERUP_DURATION
    elif powerup_type == 'lasers':
        paddle.lasers_active = True
        paddle.laser_timer = current_time + POWERUP_DURATION


def draw_elements(paddle, balls, bricks, powerups, lasers, score, lives,
                  game_over):
    """Draw all game elements on the screen."""
    screen.fill(BLACK)
    paddle.draw()
    for item in balls + bricks + powerups + lasers:
        item.draw()

    draw_text(f"Score: {score}", 10, 10)
    draw_text(f"Lives: {lives}", SCREEN_WIDTH - 100, 10)

    if game_over:
        message = "YOU WIN!" if not bricks else "GAME OVER"
        draw_text(message, SCREEN_WIDTH // 2 - 100,
                  SCREEN_HEIGHT // 2 - 50)
        draw_text("Press 'R' to Restart", SCREEN_WIDTH // 2 - 150,
                  SCREEN_HEIGHT // 2)

    pygame.display.flip()


def main():
    """Run the main game loop and logic."""
    paddle = Paddle()
    balls = [Ball(paddle.rect.centerx, paddle.rect.top - BALL_RADIUS,
                  on_paddle=True)]
    bricks = create_bricks()
    powerups = []
    lasers = []
    score = 0
    lives = LIVES
    game_over = False
    running = True

    while running:
        running = handle_input(paddle, balls, lasers)

        if not game_over:
            score, lives, game_over = update_game_state(
                paddle, balls, bricks, powerups, lasers, score, lives)

        draw_elements(paddle, balls, bricks, powerups, lasers, score, lives,
                      game_over)

        clock.tick(60)

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()
