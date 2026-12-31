import pygame
from scripts.util import load_image

class Soul(pygame.sprite.Sprite):
    # One soul lying on the floor, waiting to be picked up
    def __init__(self, x, y, block):
        super().__init__()
        self.image = load_image('extras/soul.png')
        self.rect = self.image.get_rect(center=(x, y))
        self.current_block = list(block) # the room it was dropped in

    def draw(self, surface):
        surface.blit(self.image, self.rect)
