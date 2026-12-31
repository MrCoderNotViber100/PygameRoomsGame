import pygame

class Item:
    def __init__(self,name,image,item_type,held_offset=None,rotation_offset=0,attack_frames=None,attack_frame_duration=0.06,damage=10, hitbox_size=(30,0), hitbox_offset=(30,0)):
        self.name = name
        self.image = image
        self.item_type = item_type
        self.held_offset = (pygame.Vector2(held_offset) if held_offset is not None else None)
        self.rotation_offset = rotation_offset
        self.attack_frames = attack_frames if attack_frames is not None else [image]
        self.attack_frame_duration = float(attack_frame_duration)
        self.damage = damage
        self.base_damage = damage # what reset_game_values() puts damage back to
        self.hitbox_size = hitbox_size
        self.hitbox_offset = pygame.Vector2(hitbox_offset)
        self.hit_enemies = set()

    def draw_held(self, surface, player_center, player_angle, image=None):
        if self.held_offset is None:
            return
        image_to_draw = self.image if image is None else image
        rotated_image = pygame.transform.rotate(image_to_draw,player_angle + self.rotation_offset)
        offset = self.held_offset.rotate(-player_angle)
        item_center = pygame.Vector2(player_center) + offset
        item_rect = rotated_image.get_rect(center=item_center)
        surface.blit(rotated_image, item_rect)

    def get_hitbox(self, player_center, player_angle):
        offset = self.hitbox_offset.rotate(-player_angle)
        hitbox_center = pygame.Vector2(player_center) + offset
        hitbox = pygame.Rect(0, 0, *self.hitbox_size)
        hitbox.center = hitbox_center
        return hitbox
