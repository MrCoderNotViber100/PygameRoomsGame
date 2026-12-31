import pygame,math,random
from scripts.pathfinding import astar
from scripts.souls import Soul

class Enemy(pygame.sprite.Sprite):
    def __init__(
        self, x, y, idle_image, walk_frames, speed=2, max_health=100, knockback_resistance=0.9, soulAmount=1,
        attack_frames=None, attack_damage=15, attack_range=60, attack_cooldown=1.0, attack_frame_duration=0.09, attack_hit_frame=3, attack_hitbox_size=(64, 50)):
        
        super().__init__()
        self.max_health = max_health
        self.soulAmount = soulAmount # how many souls it drops when it dies
        self.health = max_health

        self.image = idle_image
        self.idle_image = idle_image
        self.walk_frames = walk_frames

        self.rect = pygame.Rect(0, 0, 35, 35)
        self.rect.center = (x, y)
        self.speed = speed

        self.frame_index = 0
        self.animation_timer = 0
        self.frame_duration = 0.24
        self.moving = False
        self.current_angle = 0
        self.target_angle = 0
        self.turn_speed = 540
        self.flash_timer = 0
        self.knockback = pygame.Vector2(0, 0)
        self.knockback_resistance = knockback_resistance # *= for knockback, higher num -> more knockback

        # --- ATTACKING --- #
        self.attack_frames = attack_frames if attack_frames is not None else [idle_image]
        self.attack_damage = attack_damage
        self.attack_range = attack_range
        self.attack_cooldown = attack_cooldown
        self.attack_cooldown_timer = 0
        self.attack_frame_duration = attack_frame_duration
        self.attack_hit_frame = min(attack_hit_frame, len(self.attack_frames) - 1)
        self.attack_hitbox_size = attack_hitbox_size
        self.attacking = False
        self.attack_timer = 0
        self.attack_frame_index = 0
        self.attack_has_hit = False
        self.attack_direction = pygame.Vector2(0, 1)

        # --- PATHING --- #
        self.path = []
        self.path_index = 0
        self.repath_timer = 0
        self.direct_chase = False
        self.current_block = [0,0]

    def take_damage(self, amount):
        self.flash_timer = 0.12
        if amount <= 0 or self.health <= 0:
            return False
        self.health = max(0, self.health - amount)
        if self.health == 0:
            self.kill()
            return 1
        return 0

    def dropSouls(self, souls):
        for i in range(self.soulAmount):
            x = self.rect.centerx + random.randint(-15, 15) # spread out so they don't stack
            y = self.rect.centery + random.randint(-15, 15)
            souls.add(Soul(x, y, self.current_block))

    def apply_knockback(self, collision_tiles):
        if self.knockback.length() < 1:
            return
        dx = round(self.knockback.x)
        dy = round(self.knockback.y)
        self.rect.x += dx
        for tile in collision_tiles:
            if self.rect.colliderect(tile):
                if dx > 0:
                    self.rect.right = tile.left
                elif dx < 0:
                    self.rect.left = tile.right
        self.rect.y += dy
        for tile in collision_tiles:
            if self.rect.colliderect(tile):
                if dy > 0:
                    self.rect.bottom = tile.top
                elif dy < 0:
                    self.rect.top = tile.bottom
        self.rect.clamp_ip(pygame.Rect(160, 0, 640, 640)) # stay inside the room
        self.knockback *= 0.8

    def white_image(self):
        whiteImage = pygame.mask.from_surface(self.image)
        return whiteImage.to_surface(setcolor=(255, 255, 255, 255), unsetcolor=(0, 0, 0, 0))

    def get_attack_hitbox(self):
        hitbox = pygame.Rect(0, 0, *self.attack_hitbox_size)
        offset_distance = self.rect.width / 2 + self.attack_hitbox_size[0] / 2 - 6
        hitbox_center = (pygame.Vector2(self.rect.center) + self.attack_direction * offset_distance)
        hitbox.center = (round(hitbox_center.x), round(hitbox_center.y))
        return hitbox

    def get_tile_position(self):
        tile_x = (self.rect.centerx - 160)//64
        tile_y = self.rect.centery//64
        return int(tile_x), int(tile_y)

    def find_path(self, grid, target):
        start = self.get_tile_position()
        self.path = astar(grid, start, target)
        if start == target:
            self.path = [target]
        self.path_index = 0

    def check_LOS(self, grid, start, goal):
        x0, y0 = start
        x1, y1 = goal
        dx = abs(x1 - x0)
        dy = abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1

        error = dx - dy
        while True:
            if (x0 < 0 or x0 >= len(grid[0]) or
                y0 < 0 or y0 >= len(grid)):
                return False
            if grid[y0][x0] == 1:
                return False
            if (x0, y0) == (x1, y1):
                return True
            e2 = 2 * error
            if e2 > -dy:
                error -= dy
                x0 += sx
            if e2 < dx:
                error += dx
                y0 += sy

    def update(self, player_rect, player_block, tilemaps_created, blocks_created, dt):
        enemy_map = tilemaps_created[tuple(self.current_block)]
        grid = enemy_map.pathfinding_grid
        collision_tiles = enemy_map.collision_tiles
        self.apply_knockback(collision_tiles)
        previous_position = self.rect.center
        self.repath_timer += 1
        passDoor = False

        self.attack_cooldown_timer = max(0, self.attack_cooldown_timer - dt)
        if self.attacking:
            self.attack_timer += dt
            self.attack_frame_index = min(int(self.attack_timer / self.attack_frame_duration),len(self.attack_frames) - 1)
            self.moving = False

            damage_to_player = 0
            if not self.attack_has_hit and self.attack_frame_index >= self.attack_hit_frame:
                self.attack_has_hit = True
                if self.current_block == player_block:
                    player_tile = ((player_rect.centerx - 160) // 64, player_rect.centery // 64)
                    enemy_tile = self.get_tile_position()
                    has_line_of_sight = self.check_LOS(grid, enemy_tile, player_tile)
                    if has_line_of_sight and self.get_attack_hitbox().colliderect(player_rect):
                        damage_to_player = self.attack_damage

            attack_duration = len(self.attack_frames) * self.attack_frame_duration
            if self.attack_timer >= attack_duration:
                self.attacking = False
                self.attack_timer = 0
                self.attack_frame_index = 0
                self.attack_cooldown_timer = self.attack_cooldown
            return damage_to_player

        if self.current_block == player_block and self.attack_cooldown_timer <= 0:
            direction_to_player = pygame.Vector2(player_rect.center) - pygame.Vector2(self.rect.center)
            if direction_to_player.length() <= self.attack_range:
                if direction_to_player.length() > 0:
                    self.attack_direction = direction_to_player.normalize()
                self.target_angle = -math.degrees(math.atan2(self.attack_direction.y, self.attack_direction.x)) - 90
                self.attacking = True
                self.attack_timer = 0
                self.attack_frame_index = 0
                self.attack_has_hit = False
                self.moving = False
                return 0

        if self.repath_timer >= 20: # recalculates path every 20frames (1/3 sec)
            self.repath_timer = 0
            if self.current_block != player_block:
                self.direct_chase = False
                if self.current_block[0] < player_block[0]:
                    self.find_path(grid, (9,5))
                elif self.current_block[0] > player_block[0]: 
                    self.find_path(grid, (0,5))
                elif self.current_block[1] < player_block[1]: 
                    self.find_path(grid, (4,9))
                elif self.current_block[1] > player_block[1]: 
                    self.find_path(grid, (4,0))
            else:
                player_tile = ((player_rect.centerx - 160)//64, player_rect.centery//64)
                enemy_tile = ((self.rect.centerx - 160)//64, self.rect.centery//64)

                self.direct_chase = self.check_LOS(grid, enemy_tile, player_tile)
                if not self.direct_chase:
                    self.find_path(grid, player_tile)
        
        if self.current_block == player_block and self.direct_chase:
            direction = pygame.Vector2(player_rect.center) - pygame.Vector2(self.rect.center)
            if direction.length() > 0:
                direction = direction.normalize()
                dx = round(direction.x * self.speed)
                dy = round(direction.y * self.speed)

                self.rect.x += dx
                for collision_rect in collision_tiles:
                    if self.rect.colliderect(collision_rect):
                        if dx > 0:
                            self.rect.right = collision_rect.left
                        elif dx < 0:
                            self.rect.left = collision_rect.right
                self.rect.y += dy
                for collision_rect in collision_tiles:
                    if self.rect.colliderect(collision_rect):
                        if dy > 0:
                            self.rect.bottom = collision_rect.top
                        elif dy < 0:
                            self.rect.top = collision_rect.bottom
        else:
            if self.path_index < len(self.path):
                target_x, target_y = self.path[self.path_index]
                target_x = 160 + target_x * 64 + 32
                target_y = target_y * 64 + 32

                direction = pygame.Vector2(target_x - self.rect.centerx, target_y - self.rect.centery)
                if direction.length() <= self.speed:
                    self.rect.center = (target_x, target_y)
                    passDoor = True
                    self.path_index += 1
                else:
                    direction = direction.normalize()
                    dx = round(direction.x * self.speed)
                    dy = round(direction.y * self.speed)
                    
                    self.rect.x += dx
                    for collision_rect in collision_tiles:
                        if self.rect.colliderect(collision_rect):
                            if dx > 0:
                                self.rect.right = collision_rect.left
                            elif dx < 0:
                                self.rect.left = collision_rect.right
                    self.rect.y += dy
                    for collision_rect in collision_tiles:
                        if self.rect.colliderect(collision_rect):
                            if dy > 0:
                                self.rect.bottom = collision_rect.top
                            elif dy < 0:
                                self.rect.top = collision_rect.bottom

        if self.rect.centerx == 768 and passDoor == True:
            east_block = (self.current_block[0] + 1, self.current_block[1])
            if east_block in blocks_created:
                current_file = blocks_created[tuple(self.current_block)]
                current_roomName = current_file.split("_")[0]
                neighbour_file = blocks_created[east_block]
                neighbour_roomName = neighbour_file.split("_")[0]
                if "E" in current_roomName and "W" in neighbour_roomName:
                    self.current_block[0] += 1
                    self.rect.centerx = 161
        elif self.rect.centerx == 192 and passDoor == True:
            west_block = (self.current_block[0] - 1, self.current_block[1])
            if west_block in blocks_created:
                current_file = blocks_created[tuple(self.current_block)]
                current_roomName = current_file.split("_")[0]
                neighbour_file = blocks_created[west_block]
                neighbour_roomName = neighbour_file.split("_")[0]
                if "W" in current_roomName and "E" in neighbour_roomName:
                    self.current_block[0] -= 1
                    self.rect.centerx = 799
        elif self.rect.centery == 32 and passDoor == True:
            north_block = (self.current_block[0], self.current_block[1] - 1)
            if north_block in blocks_created:
                current_file = blocks_created[tuple(self.current_block)]
                current_roomName = current_file.split("_")[0]
                neighbour_file = blocks_created[north_block]
                neighbour_roomName = neighbour_file.split("_")[0]
                if "N" in current_roomName and "S" in neighbour_roomName:
                    self.current_block[1] -= 1
                    self.rect.centery = 639
        elif self.rect.centery == 608 and passDoor == True:
            south_block = (self.current_block[0], self.current_block[1] + 1)
            if south_block in blocks_created:
                current_file = blocks_created[tuple(self.current_block)]
                current_roomName = current_file.split("_")[0]
                neighbour_file = blocks_created[south_block]
                neighbour_roomName = neighbour_file.split("_")[0]
                if "S" in current_roomName and "N" in neighbour_roomName:
                    self.current_block[1] += 1
                    self.rect.centery = 1

        movement_direction = pygame.Vector2(self.rect.center) - pygame.Vector2(previous_position)
        self.moving = movement_direction.length() > 0
        if self.moving and movement_direction.length() <= self.speed * 2:
            self.target_angle = -math.degrees(math.atan2(movement_direction.y, movement_direction.x)) - 90
        return 0

    def update_animation(self, dt):
        self.flash_timer = max(0, self.flash_timer - dt)
        if self.attacking:
            current_image = self.attack_frames[self.attack_frame_index]
            self.frame_index = 0
            self.animation_timer = 0
        elif self.moving:
            self.animation_timer += dt
            while self.animation_timer >= self.frame_duration:
                self.animation_timer -= self.frame_duration
                self.frame_index = (self.frame_index + 1) % len(self.walk_frames)
            current_image = self.walk_frames[self.frame_index]
        else:
            current_image = self.idle_image
            self.frame_index = 0
            self.animation_timer = 0
        
        difference = (self.target_angle - self.current_angle + 180) % 360 - 180
        rotation_step = self.turn_speed * dt
        if abs(difference) <= rotation_step:
            self.current_angle = self.target_angle
        else:
            if difference > 0:
                self.current_angle += rotation_step
            else:
                self.current_angle -= rotation_step
        self.current_angle %= 360
        self.image = pygame.transform.rotate(current_image, self.current_angle + 180)

    def draw(self, surface, alpha=255):
        image = self.image
        if self.flash_timer > 0:
            image = self.white_image()
        if alpha < 255:
            image = image.copy()
            image.set_alpha(alpha)
        rotated_rect = image.get_rect(center=self.rect.center)
        surface.blit(image, rotated_rect)
        self.draw_health_bar(surface, alpha)

    def draw_health_bar(self, surface, alpha=255):
        bar_width = 50
        bar_height = 6
        x = self.rect.centerx - bar_width // 2
        y = self.rect.top - 30

        bar = pygame.Surface((bar_width, bar_height))
        bar.fill((150,0,0))
        pygame.draw.rect(bar,(0,255,0),(0,0,(bar_width*(self.health/self.max_health)),bar_height))
        bar.set_alpha(alpha)
        surface.blit(bar,(x,y))