import pygame

class Button:
    def __init__(self, text, font, center):
        self.normal_image = font.render(text, True, "white")
        self.hover_image = font.render(text, True, "yellow")
        self.rect = self.normal_image.get_rect(center=center)

    def is_hovered(self):
        return self.rect.collidepoint(pygame.mouse.get_pos())

    def draw(self, surface, selected=False):
        if self.is_hovered() or selected:
            surface.blit(self.hover_image, self.rect)
        else:
            surface.blit(self.normal_image, self.rect)