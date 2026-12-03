import pygame
import random
import math
import sys

pygame.init()

WIDTH, HEIGHT = 950, 650
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Bioluminescent Mushroom Grove — Pygame")
clock = pygame.time.Clock()

# Palette Nocturne Cosy & Bioluminescente
BG_COLOR = (12, 15, 28)
MOSS_DARK = (26, 42, 38)
MOSS_LIGHT = (38, 62, 54)
STEM_COLOR = (238, 232, 246)
TEXT_COLOR = (244, 246, 255)
GRAY = (132, 140, 168)

MUSHROOM_PALETTES = [
    {"name": "Rose Lunaire", "cap": (255, 138, 195), "spots": (255, 224, 240), "glow": (255, 145, 200)},
    {"name": "Cyan Boréal", "cap": (118, 225, 245), "spots": (220, 252, 255), "glow": (120, 230, 250)},
    {"name": "Lavande Douce", "cap": (184, 145, 255), "spots": (242, 232, 255), "glow": (188, 150, 255)},
    {"name": "Menthe Nuit", "cap": (125, 238, 185), "spots": (226, 255, 240), "glow": (130, 242, 190)},
]

font_medium = pygame.font.SysFont("Arial", 20, bold=True)
font_small = pygame.font.SysFont("Arial", 14)


class Spore:
    def __init__(self, x, y, color, burst=False):
        self.x = float(x)
        self.y = float(y)
        angle = random.uniform(0, math.pi * 2)
        speed = random.uniform(0.6, 1.8) if burst else random.uniform(0.25, 0.75)
        self.vx = math.cos(angle) * speed
        self.vy = (math.sin(angle) * speed) - (0.7 if burst else 0.45)
        self.color = color
        self.radius = random.uniform(2.5, 4.5) if burst else random.uniform(2.0, 3.5)
        self.phase = random.uniform(0, math.pi * 2)
        self.life = random.randint(120, 190) if burst else random.randint(170, 260)
        self.max_life = self.life

    def update(self, mouse_pos):
        self.phase += 0.07
        drift_x = math.sin(self.phase) * 0.35

        if mouse_pos[1] > 75:
            dx = self.x - mouse_pos[0]
            dy = self.y - mouse_pos[1]
            dist = math.hypot(dx, dy)
            if 0 < dist < 85:
                push = (85 - dist) / 85 * 0.16
                self.vx += (dx / dist) * push
                self.vy += (dy / dist) * push

        self.x += self.vx + drift_x
        self.y += self.vy
        self.vx *= 0.985
        self.vy *= 0.99
        self.life -= 1

    def draw(self, surface):
        if self.life <= 0:
            return
        alpha = max(0, min(230, int((self.life / self.max_life) * 230)))
        r = max(2, int(self.radius * (0.8 + 0.2 * math.sin(self.phase))))
        halo_r = r * 3
        surf = pygame.Surface((halo_r * 2, halo_r * 2), pygame.SRCALPHA)
        pygame.draw.circle(surf, (*self.color, alpha // 4), (halo_r, halo_r), halo_r)
        pygame.draw.circle(surf, (*self.color, alpha), (halo_r, halo_r), r)
        surface.blit(surf, (int(self.x) - halo_r, int(self.y) - halo_r))


class BioluminescentMushroom:
    def __init__(self, x, y, palette, scale=1.0):
        self.x = float(x)
        self.y = float(y)
        self.palette = palette
        self.scale = scale
        self.pulse_phase = random.uniform(0, math.pi * 2)
        self.spore_timer = random.randint(35, 95)

    def update(self, mouse_pos, spores):
        self.pulse_phase += 0.04
        near_cursor = mouse_pos[1] > 75 and math.hypot(mouse_pos[0] - self.x, (mouse_pos[1] - 25) - self.y) < 110
        rate = 22 if near_cursor else 68

        self.spore_timer += 1
        if self.spore_timer >= rate:
            self.spore_timer = 0
            cap_y = self.y - 24 * self.scale
            spores.append(
                Spore(
                    self.x + random.uniform(-12 * self.scale, 12 * self.scale),
                    cap_y,
                    self.palette["glow"],
                    burst=near_cursor,
                )
            )

    def draw(self, surface, mouse_pos):
        ix, iy = int(self.x), int(self.y)
        s = self.scale
        near_cursor = mouse_pos[1] > 75 and math.hypot(mouse_pos[0] - self.x, (mouse_pos[1] - 25) - self.y) < 110
        pulse = 0.8 + 0.2 * math.sin(self.pulse_phase)
        boost = 1.35 if near_cursor else 1.0

        # Lueur bioluminescente autour du chapeau
        glow_r = int(42 * s * pulse * boost)
        g_surf = pygame.Surface((glow_r * 2, glow_r * 2), pygame.SRCALPHA)
        alpha = min(95, int((38 if not near_cursor else 68) * pulse))
        pygame.draw.circle(g_surf, (*self.palette["glow"], alpha), (glow_r, glow_r), glow_r)
        surface.blit(g_surf, (ix - glow_r, iy - int(22 * s) - glow_r))

        # Pied du champignon
        stem_w = max(6, int(10 * s))
        stem_h = max(12, int(24 * s))
        pygame.draw.rect(surface, STEM_COLOR, (ix - stem_w // 2, iy - stem_h, stem_w, stem_h), border_radius=4)

        # Chapeau arrondi et petits points lumineux
        cap_w = max(22, int(44 * s))
        cap_h = max(14, int(24 * s))
        cap_y = iy - stem_h - cap_h // 2
        pygame.draw.ellipse(surface, self.palette["cap"], (ix - cap_w // 2, cap_y, cap_w, cap_h))

        spot_r = max(2, int(3.5 * s))
        for dx_off, dy_off in [(-0.22, 0.25), (0.05, -0.05), (0.24, 0.22)]:
            pygame.draw.circle(
                surface,
                self.palette["spots"],
                (int(ix + cap_w * dx_off), int(cap_y + cap_h * dy_off)),
                spot_r,
            )


ground_top_y = HEIGHT - 155
mushrooms = [
    BioluminescentMushroom(WIDTH // 2 - 170, ground_top_y + 45, MUSHROOM_PALETTES[0], scale=1.05),
    BioluminescentMushroom(WIDTH // 2 - 45, ground_top_y + 75, MUSHROOM_PALETTES[1], scale=0.85),
    BioluminescentMushroom(WIDTH // 2 + 85, ground_top_y + 40, MUSHROOM_PALETTES[2], scale=1.15),
    BioluminescentMushroom(WIDTH // 2 + 210, ground_top_y + 82, MUSHROOM_PALETTES[3], scale=0.9),
]
spores = []
bg_stars = [
    (random.randint(40, WIDTH - 40), random.randint(80, ground_top_y - 40), random.uniform(0, math.pi * 2))
    for _ in range(30)
]

running = True
while running:
    mouse_pos = pygame.mouse.get_pos()

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        elif event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:
                mx, my = mouse_pos
                if ground_top_y + 12 <= my <= HEIGHT - 20 and len(mushrooms) < 18:
                    pal = random.choice(MUSHROOM_PALETTES)
                    new_m = BioluminescentMushroom(mx, my, pal, scale=random.uniform(0.75, 1.2))
                    mushrooms.append(new_m)
                    for _ in range(10):
                        spores.append(Spore(mx, my - 22, pal["glow"], burst=True))

        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_s:
                for m in mushrooms:
                    for _ in range(5):
                        spores.append(Spore(m.x, m.y - 24 * m.scale, m.palette["glow"], burst=True))
            elif event.key == pygame.K_r:
                mushrooms = [
                    BioluminescentMushroom(WIDTH // 2 - 170, ground_top_y + 45, MUSHROOM_PALETTES[0], scale=1.05),
                    BioluminescentMushroom(WIDTH // 2 - 45, ground_top_y + 75, MUSHROOM_PALETTES[1], scale=0.85),
                    BioluminescentMushroom(WIDTH // 2 + 85, ground_top_y + 40, MUSHROOM_PALETTES[2], scale=1.15),
                ]
                spores = []

    for m in mushrooms:
        m.update(mouse_pos, spores)

    for sp in spores[:]:
        sp.update(mouse_pos)
        if sp.life <= 0 or sp.y < 70:
            spores.remove(sp)

    # --- RENDU GRAPHIQUE ---
    screen.fill(BG_COLOR)

    ticks = pygame.time.get_ticks()
    for sx, sy, sphase in bg_stars:
        b = int(110 + math.sin(ticks * 0.003 + sphase) * 80)
        pygame.draw.circle(screen, (b, b + 12, 255), (sx, sy), 2)

    # Sol moussue de la clairière
    pygame.draw.rect(screen, MOSS_DARK, (0, ground_top_y, WIDTH, HEIGHT - ground_top_y))
    pygame.draw.rect(screen, MOSS_LIGHT, (0, ground_top_y + 48, WIDTH, HEIGHT - ground_top_y - 48))
    pygame.draw.line(screen, (64, 98, 86), (0, ground_top_y), (WIDTH, ground_top_y), 3)

    # Champignons triés par profondeur (y)
    for m in sorted(mushrooms, key=lambda item: item.y):
        m.draw(screen, mouse_pos)

    # Spores lumineuses flottantes
    for sp in spores:
        sp.draw(screen)

    # --- HUD ET INSTRUCTIONS ---
    title_txt = font_medium.render("BIOLUMINESCENT MUSHROOM GROVE — CLAIRIÈRE & SPORES", True, TEXT_COLOR)
    screen.blit(title_txt, (WIDTH // 2 - title_txt.get_width() // 2, 12))

    stats_txt = font_small.render(
        f"Champignons : {len(mushrooms)} | Spores actives : {len(spores)}",
        True,
        MUSHROOM_PALETTES[0]["glow"],
    )
    screen.blit(stats_txt, (40, 42))

    inst_txt = font_small.render("CLIC SUR LA MOUSSE : Faire pousser | S : Nuage de spores | SOURIS : Illuminer | R : Reset", True, GRAY)
    screen.blit(inst_txt, (WIDTH - inst_txt.get_width() - 40, 42))

    pygame.display.flip()
    clock.tick(60)

pygame.quit()
sys.exit()