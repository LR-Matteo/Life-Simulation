import pygame
from visualisation.rendu_herbivore import RenduHerbivore
from visualisation.rendu_herbivore import FakeHerbivoreSysteme

pygame.init()

CELL_SIZE = 32
GRID_W, GRID_H = 20, 12

screen = pygame.display.set_mode(
    (GRID_W * CELL_SIZE, GRID_H * CELL_SIZE)
)
pygame.display.set_caption("Test rendu herbivore")

clock = pygame.time.Clock()

# Renderer + faux herbivores
rendu = RenduHerbivore(cell_size=CELL_SIZE)
herbivores = FakeHerbivoreSysteme()

running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    screen.fill((30, 30, 30))

    # Dessin des créatures
    rendu.dessiner(screen, herbivores)

    pygame.display.flip()
    clock.tick(60)

pygame.quit()
