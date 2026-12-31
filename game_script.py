import sys, pygame, math, random
from scripts.tile import *
from scripts.util import load_image, load_font, load_frames
from scripts.enemy import Enemy
from scripts.items import Item
from scripts.combat import damage_enemies_in_rect
from scripts.enemy_types import FastEnemy, TankEnemy
from scripts.buttons import Button
pygame.init()

window = (960, 736)
screen = pygame.display.set_mode(window)
canvas = pygame.Surface(window)
clock = pygame.time.Clock()

# --- PLAYER ATTRIBUTES --- #
player_speed = 5
player_idle = load_image('entities/player.png')
player_walk_frames = [load_image('entities/player_walk_one.png'),load_image('entities/player_walk_two.png'),load_image('entities/player_walk_three.png'),load_image('entities/player_walk_four.png'),load_image('entities/player_walk_five.png'),load_image('entities/player_walk_six.png'),load_image('entities/player_walk_seven.png'),load_image('entities/player_walk_eight.png'),load_image('entities/player_walk_nine.png'),load_image('entities/player_walk_ten.png'),load_image('entities/player_walk_eleven.png')]
for i in range(len(player_walk_frames)):
    player_walk_frames[i] = pygame.transform.scale(player_walk_frames[i], (60, 60))
player = pygame.transform.scale(player_idle, (60, 60))
player_rect = player.get_rect()
player_rect.topleft = (170,320)
player_angle = 0

using_item = False
item_use_timer = 0
previous_angle = 0
item_bob = 0

frame_index = 0
animation_timer = 0
frame_duration = 0.3

current_angle = 0
target_angle = 0
turn_speed = 720

player_max_health = 200
player_health = player_max_health
player_kills = 0

# --- ENEMIES --- #
enemy_idle = load_image('entities/enemy.png')
enemy_walk_frames = [load_image('entities/enemy_walk_one.png'),load_image('entities/enemy_walk_two.png'),load_image('entities/enemy_walk_three.png'),load_image('entities/enemy_walk_four.png'),load_image('entities/enemy_walk_five.png'),load_image('entities/enemy_walk_six.png'),load_image('entities/enemy_walk_seven.png'),load_image('entities/enemy_walk_eight.png'),]
enemy_idle = pygame.transform.scale(enemy_idle, (60, 60))
fast_idle = load_image('entities/fast_enemy.png')
fast_idle = pygame.transform.scale(fast_idle, (52, 52))
fast_walk_frames = load_frames('entities/fast_enemy_walk', 4, (52, 52))
fast_attack_frames = load_frames('entities/fast_enemy_attack', 6, (52, 52))

for i in range(len(enemy_walk_frames)):
    enemy_walk_frames[i] = pygame.transform.scale(enemy_walk_frames[i], (60, 60))
enemy_attack_frames = load_frames('entities/enemy_attack', 6, (60, 96)) # taller than 60 so the arms have room to reach

def resize_frames(frames, multiplier): # _____ REMOVE L8R to make OWN DRAWINGS
    resized = []
    for frame in frames:
        resized.append(pygame.transform.scale_by(frame, multiplier))
    return resized
tank_idle = pygame.transform.scale(enemy_idle, (90, 90))
tank_walk_frames = resize_frames(enemy_walk_frames, 1.5)
tank_attack_frames = resize_frames(enemy_attack_frames, 1.5) # _______

enemies = pygame.sprite.Group()
souls = pygame.sprite.Group() # souls lying on the floor
soul_count = 0 # souls the player has picked up
enemy_types = [
    (Enemy, enemy_idle, enemy_walk_frames, enemy_attack_frames),
    (FastEnemy, fast_idle, fast_walk_frames, fast_attack_frames),
    (TankEnemy, tank_idle, tank_walk_frames, tank_attack_frames)]

difficulty_multiplier = 1

# --- TILEMAP --- #
n_block_list = ["NESW_CLOSED.csv", "NESW_OPEN.csv", "NS_OPEN.csv"]
e_block_list = ["ESW_CLOSED.csv", "EW_CLOSED.csv", "EW_SPLIT.csv", "EW_SPLIT_VAR.csv", "NESW_CLOSED.csv", "NESW_OPEN.csv"]
s_block_list = ["SW_OPEN.csv", "ESW_CLOSED.csv", "NESW_CLOSED.csv", "NESW_OPEN.csv", "NS_OPEN.csv"]
w_block_list = ["SW_OPEN.csv", "ESW_CLOSED.csv", "EW_CLOSED.csv", "EW_SPLIT.csv", "EW_SPLIT_VAR.csv", "NESW_CLOSED.csv", "NESW_OPEN.csv"]
blocks_created = {(0,0): "NESW_OPEN.csv"}
current_block = [0,0]
blocksPassed  = 0

tilemap = TileMap('data/maps/NESW_OPEN.csv')
tilemaps_created = {(0,0): tilemap}

# --- EXTRAS --- #
hotbarSlot = load_image('extras/hotbarSlot.png')
hotbarSlot_selected = load_image('extras/hotbarSlot_selected.png')

hotbar = [None] * 10
selected_slot = 0
selected_item = None
active_item = None

sword_image = load_image("extras/sword.png")
sword_image = pygame.transform.scale(sword_image, (60, 60))
sword_attack_frames = load_frames('extras/sword_attack', 6, (220, 220))
sword = Item("Sword",sword_image,"weapon",held_offset=(27, -32),damage=30,hitbox_size=(65, 65),hitbox_offset=(20, -50),attack_frames=sword_attack_frames)

axe_image = pygame.transform.scale(load_image("extras/axe.png"), (45, 63))
axe_attack_frames = load_frames('extras/axe_attack', 6, (220, 220))
axe = Item("Axe",axe_image,"weapon",held_offset=(27, -22),damage=60,hitbox_size=(90, 90),hitbox_offset=(20, -55),attack_frames=axe_attack_frames,attack_frame_duration=0.09)

dagger_image = pygame.transform.scale(load_image("extras/dagger.png"), (20, 36))
dagger_attack_frames = load_frames('extras/dagger_attack', 6, (60, 130))
dagger = Item("Dagger",dagger_image,"weapon",held_offset=(27, -20),damage=15,hitbox_size=(45, 60),hitbox_offset=(20, -55),attack_frames=dagger_attack_frames,attack_frame_duration=0.04)

weapons = [sword, axe, dagger]
hotbar[:3] = weapons
attack_frame_index = 0

# --- FUNCTIONS --- #
def choose_block(block_list, current_block, blocks_created):
    global blocksPassed, difficulty_multiplier
    current_block = tuple(current_block)
    if current_block in blocks_created:
        block = blocks_created[current_block]
    else:
        if random.randint(1,100) == 1:
            block = "SECRET_ROOM.csv"
        else:
            block = random.choice(block_list)
        blocks_created[current_block] = block
        new_block = TileMap(f'data/maps/{block}')
        tilemaps_created[current_block] = new_block
        blocksPassed += 1
        spawn_enemies(new_block.pathfinding_grid, current_block, enemies)
        difficulty_multiplier *= 1.02
    return tilemaps_created[current_block]

def spawn_enemies(grid, block_position, enemy_group):
    walkable_tiles = []
    for y, row in enumerate(grid):
        for x, tile in enumerate(row):
            if tile == 0:
                walkable_tiles.append((x, y))
    if not walkable_tiles:
        return []
    spawn_amount = min(random.randint(2,4), len(walkable_tiles))
    spawn_tiles = random.sample(walkable_tiles, spawn_amount)
    spawned_enemies = []

    for tile_x, tile_y in spawn_tiles:
        x = 160 + tile_x * 64 + 32
        y = tile_y * 64 + 32
        enemy_class, idle_image, walk_frames, attack_frames = random.choice(enemy_types)
        new_enemy = enemy_class(x, y,idle_image,walk_frames,attack_frames=attack_frames)
        new_enemy.max_health = round(new_enemy.max_health * difficulty_multiplier * difficulties[difficulty][0])
        new_enemy.health = new_enemy.max_health
        new_enemy.attack_damage = round(new_enemy.attack_damage * difficulty_multiplier * difficulties[difficulty][0])
        new_enemy.current_block = list(block_position)
        enemy_group.add(new_enemy)
        spawned_enemies.append(new_enemy)
    return None

# --- GAME SCREEN --- #
game_font = load_font(34, bold=True)
text_doorsPassed = game_font.render("Rooms explored:{blocksPassed}", True, (211,211,211))
sword_hitbox = (0,0,0,0) # TO REMOVEEEEEEEEEEE

upgrades = []
upgradeMenu = load_image('extras/upgrades_background.png')
upgrade_types = {"DAMAGE": 20, "HEALTH": 50, "SPEED": 1, "LOOT": 30}
startCost = [2,2,3,4]
upgradeCost = startCost.copy() # goes up as you buy, reset_game_values() puts it back
upgrade_font = load_font(20, bold=True)
upgrade_info_font = load_font(14, bold=True)
upgrade_buttons = {}
for i, name in enumerate(upgrade_types):
    upgrade_buttons[name] = Button(name, upgrade_font, (80, 25 + i * 40))
    upgrade_buttons[name].rect.left = 6 # line the names up on the left, so the level and cost fit on the right

light_radius = 275
enemy_fade_distance = 75
darkness = pygame.Surface((960,640), pygame.SRCALPHA)
light = pygame.Surface(canvas.get_size(), pygame.SRCALPHA)
lightPolygon_points = []
gradient = pygame.Surface((light_radius * 2, light_radius * 2), pygame.SRCALPHA)
for r in range(light_radius, 0, -1):
    alpha = int(255 * (1 - r / light_radius) ** 0.9) # change "**1" for tightness of lighting
    pygame.draw.circle(gradient, (0, 0, 0, alpha), (light_radius, light_radius), r)
orange_glow = pygame.Surface((light_radius * 2, light_radius * 2))
for r in range(light_radius, 0, -1):
    strength = 1 - r / light_radius # 0 at the edge, 1 in the middle
    pygame.draw.circle(orange_glow, (int(45 * strength), int(17 * strength), 0), (light_radius, light_radius), r)
torch_glow = orange_glow
glow_layer = pygame.Surface((960,640))

def render_game(dt):
    global player_health

    canvas.fill((0, 180, 240))
    tilemap.draw_map(canvas)

    for enemy in enemies:
        damage = enemy.update(player_rect, current_block, tilemaps_created, blocks_created, dt)
        if damage > 0:
            player_health = max(0, player_health - damage)
        enemy.update_animation(dt)
        if enemy.current_block == current_block:
            distance = pygame.Vector2(player_rect.center).distance_to(enemy.rect.center)
            visibility = min(1, (light_radius + enemy_fade_distance - distance) / enemy_fade_distance)
            if visibility > 0:
                enemy.draw(canvas, int(255 * visibility))

    for soul in souls:
        if soul.current_block == current_block:
            soul.draw(canvas)

    for i, item in enumerate(hotbar):
        x = i * 96
        slot_image = hotbarSlot_selected if i == selected_slot else hotbarSlot
        canvas.blit(slot_image, (x, 640))
        if item is not None:
            item_icon_rect = item.image.get_rect(center=(x + 48, 688))
            canvas.blit(item.image, item_icon_rect)

    item_to_draw = active_item if using_item else selected_item
    if item_to_draw is not None and item_to_draw.item_type == "weapon":
        if using_item:
            item_image = item_to_draw.attack_frames[attack_frame_index]
        else:
            item_image = item_to_draw.image
        item_to_draw.draw_held(canvas,item_center,current_angle,item_image)

    canvas.blit(rotated_player, rotated_player_rect)
    pygame.draw.rect(canvas, (255, 0, 0), sword_hitbox, 2) # TOOOO REMOVEEEEEEEEE

    center = rotated_player_rect.center
    if moving or not lightPolygon_points:
        lightPolygon_points.clear()
        for angle in range(0, 360, 2):
            lightPolygon_points.append(update_lighting(center, angle, light_radius, tilemap.pathfinding_grid))
        light.fill((0, 0, 0, 0))
        if len(lightPolygon_points) >= 3:
            pygame.draw.polygon(light, (255, 255, 255, 255), lightPolygon_points)
        light.blit(gradient, (center[0] - light_radius, center[1] - light_radius),special_flags=pygame.BLEND_RGBA_MULT)

        glow_layer.fill((0, 0, 0))
        if len(lightPolygon_points) >= 3:
            pygame.draw.polygon(glow_layer, (255, 255, 255), lightPolygon_points)
        glow_layer.blit(torch_glow, (center[0] - light_radius, center[1] - light_radius), special_flags=pygame.BLEND_RGB_MULT)

    darkness.fill((0, 0, 0, 150)) # change last number for how dark it is
    darkness.blit(light, (0, 0), special_flags=pygame.BLEND_RGBA_SUB)
    canvas.blit(darkness, (0, 0))
    #canvas.blit(glow_layer, (0, 0), special_flags=pygame.BLEND_RGB_ADD)

    canvas.blit(upgradeMenu,(0,0))
    for i, (name, button) in enumerate(upgrade_buttons.items()):
        button.draw(canvas)
        level_text = upgrade_info_font.render(f"Lvl {upgrades.count(name)}", True, "white")
        cost_text = upgrade_info_font.render(f"Cost {upgradeCost[i]}", True, (0, 50, 130))
        canvas.blit(level_text, level_text.get_rect(midleft=(103, button.rect.centery - 8)))
        canvas.blit(cost_text, cost_text.get_rect(midleft=(103, button.rect.centery + 8)))
    canvas.blit(game_font.render(f"Rooms:{blocksPassed}", True, (211,211,211)),(180,530))
    canvas.blit(game_font.render(f"Souls:{soul_count}", True, (0,162,232)),(180,565))
    draw_player_health_bar(canvas)
    screen.blit(canvas, (0, 0))

# --- HOME SCREEN --- #
home_font = load_font(50)
play_button = Button("PLAY", home_font, (480, 390))
difficulties = {"EASY": (0.5, 1.25), "NORMAL": (1, 1), "HARD": (2, 0.75)} # (enemy, player)
difficulty = "NORMAL"
difficulty_buttons = {}
for i, name in enumerate(difficulties):
    difficulty_buttons[name] = Button(name, home_font, (230 + i * 250, 500))

text_gameNameTitle = home_font.render("OLD ROOMS SIMULATOR", True, "white")
text_gameNameTitle_rect = text_gameNameTitle.get_rect(center = (480,330))

def render_home():
    canvas.fill((50,50,50))
    play_button.draw(canvas)
    canvas.blit(text_gameNameTitle,text_gameNameTitle_rect)
    for name, button in difficulty_buttons.items():
        button.draw(canvas, selected=(name == difficulty))
    screen.blit(canvas, (0,0))

# --- GAMEOVER SCREEN --- #
gameover_font = load_font(80)
button_font = load_font(40)
stats_font = load_font(32)
stats_title_font = load_font(40, bold=True)
text_gameover = gameover_font.render("GAMEOVER", True, "white")
text_gameover_rect = text_gameover.get_rect(center = (480, 150))
home_button = Button("BACK HOME", button_font, (480, 620))

def get_gameover_stats():
    inventory_items = [item.name for item in hotbar if item is not None]
    upgrade_names = []
    for name in upgrade_types:  # each kind of upgrade once
        count = upgrades.count(name)  # how many times it was bought
        if count > 0:
            upgrade_names.append(f"{name} x{count}")
    return [
        ("Rooms explored", str(blocksPassed)),
        ("Enemies killed", str(player_kills)),
        ("Items in inventory", f"{len(inventory_items)}" + (f"  ({', '.join(inventory_items)})" if inventory_items else "")),
        ("Upgrades", f"{len(upgrades)}" + (f"  ({', '.join(upgrade_names)})" if upgrade_names else "")),
    ]

def draw_stats_panel():
    panel_rect = pygame.Rect(0, 0, 640, 300)
    panel_rect.center = (480, 380)
    panel = pygame.Surface(panel_rect.size, pygame.SRCALPHA)
    panel.fill((0, 0, 0, 0))
    canvas.blit(panel, panel_rect)

    title = stats_title_font.render("STATS", True, (255, 215, 0))
    canvas.blit(title, title.get_rect(center = (480, panel_rect.top + 35)))

    y = panel_rect.top + 90
    for label, value in get_gameover_stats():
        label_text = stats_font.render(f"{label}:", True, (211,211,211))
        value_text = stats_font.render(value, True, "white")
        canvas.blit(label_text, label_text.get_rect(midleft = (panel_rect.left + 30, y)))
        canvas.blit(value_text, value_text.get_rect(midright = (panel_rect.right - 30, y)))
        y += 50

def render_gameover():
    canvas.fill((150,0,0))
    canvas.blit(text_gameover,text_gameover_rect)
    draw_stats_panel()
    home_button.draw(canvas)
    screen.blit(canvas, (0,0))

# --- GAME WON SCREEN --- #
text_gamewon = gameover_font.render("YOU WIN!", True, (255, 215, 0))
text_gamewon_rect = text_gamewon.get_rect(center = (480, 150))

def render_gamewon():
    canvas.fill((0,150,0))
    canvas.blit(text_gamewon,text_gamewon_rect)
    draw_stats_panel()
    home_button.draw(canvas)
    screen.blit(canvas, (0,0))

def movement():
    keyPressed = pygame.key.get_pressed()
    dx = 0
    dy = 0
    if keyPressed[pygame.K_RIGHT] or keyPressed[pygame.K_d]:
        dx += 1
    if keyPressed[pygame.K_LEFT] or keyPressed[pygame.K_a]:
        dx -= 1
    if keyPressed[pygame.K_DOWN] or keyPressed[pygame.K_s]:
        dy += 1
    if keyPressed[pygame.K_UP] or keyPressed[pygame.K_w]:
        dy -= 1
    movement_direction = pygame.Vector2(dx, dy)
    if movement_direction.length() > 0:
        movement_direction.normalize_ip()

    player_rect.x += round(movement_direction.x*player_speed)
    for collision_rect in tilemap.collision_tiles:
        if player_rect.colliderect(collision_rect):
            if dx > 0:
                player_rect.right = collision_rect.left
            elif dx < 0:
                player_rect.left = collision_rect.right
    player_rect.y += round(movement_direction.y*player_speed)
    for collision_rect in tilemap.collision_tiles:
        if player_rect.colliderect(collision_rect):
            if dy > 0:
                player_rect.bottom = collision_rect.top
            elif dy < 0:
                player_rect.top = collision_rect.bottom
    return movement_direction

def update_animation(moving, dt, walk_frames, idle_image, frame_index, animation_timer, frame_duration):
    if moving:
        animation_timer += dt
        while animation_timer >= frame_duration:
            animation_timer -= frame_duration
            frame_index = (frame_index + 1) % len(walk_frames)
        current_image = walk_frames[frame_index]
        animation_progress = frame_index + animation_timer / frame_duration

        item_bob_offset = math.sin((animation_progress / len(walk_frames)) * 2 * math.pi) * 12 # change last int for how much item bob
    else:
        frame_index = 0
        animation_timer = 0
        current_image = idle_image

        item_bob_offset = 0
    return current_image, frame_index, animation_timer, item_bob_offset

def update_lighting(player_pos, angle, radius, grid):
    start_x, start_y = player_pos
    dx = math.cos(math.radians(angle))     
    dy = math.sin(math.radians(angle))

    for dist in range(0, radius, 8):       
        x = start_x + dx * dist            
        y = start_y + dy * dist
        tile_x = int((x - 160) // 64)         
        tile_y = int(y // 64)

        if not (0 <= tile_y < len(grid) and 0 <= tile_x < len(grid[0])):
            break
        elif grid[tile_y][tile_x] == 1:             
            break
    return x,y

def draw_player_health_bar(surface):
    pygame.draw.rect(surface, (150, 0, 0), (180, 610, 150, 15))
    health_ratio = max(0, player_health / player_max_health)
    pygame.draw.rect(surface, (0, 255, 0), (180, 610, 150 * health_ratio, 15))

def reset_game_values():
    global player_health, player_kills, current_block, blocksPassed, tilemap, difficulty_multiplier, player_speed, player_max_health, soul_count
    global current_angle, target_angle, previous_angle, item_bob, frame_index, animation_timer
    global using_item, item_use_timer, active_item, selected_item, selected_slot, attack_frame_index, sword_hitbox

    # --- player --- #
    player_max_health = 200
    player_health = player_max_health
    player_kills = 0
    player_rect.topleft = (170, 320)  # player_rect is an object, so changing it needs no global
    current_angle = 0
    target_angle = 0
    previous_angle = 0
    frame_index = 0
    animation_timer = 0
    item_bob = 0
    player_speed = 5

    # --- items / attacking --- #
    using_item = False
    item_use_timer = 0
    active_item = None
    attack_frame_index = 0
    sword_hitbox = (0, 0, 0, 0)
    hotbar[:] = [None] * 10
    hotbar[:3] = weapons
    for weapon in weapons:
        weapon.damage = weapon.base_damage
        weapon.hit_enemies.clear()
    selected_slot = 0
    selected_item = None
    upgrades.clear()
    upgradeCost[:] = startCost
    souls.empty()
    soul_count = 0

    # --- extras --- #
    blocks_created.clear()
    blocks_created[(0, 0)] = "NESW_OPEN.csv"
    tilemaps_created.clear()
    tilemap = TileMap('data/maps/NESW_OPEN.csv')
    tilemaps_created[(0, 0)] = tilemap
    current_block = [0, 0]
    blocksPassed = 0
    difficulty_multiplier = 1

    enemies.empty()

# ---GAME LOOP--- #
current_screen = "game"
keyPressed = pygame.key.get_pressed()
def main():
    # the game loop changes these module-level values, so declare them global
    global active_item, animation_timer, attack_angle, attack_duration, attack_frame_index, bob_vector, current_angle, current_block, current_screen, difference, dt, frame_index, item_bob, item_center, item_use_timer, keyPressed, killedEnemies, left_click_pressed, mouse_direction, mouse_pos, movement_direction, moving, player_health, player_image, player_kills, previous_angle, rotated_player, rotated_player_rect, rotation_step, selected_item, selected_slot, sword_hitbox, target_angle, tilemap, using_item, difficulty, player_max_health, player_speed, soul_count
    while True:
        dt = clock.tick(60) / 1000
        left_click_pressed = False
        mouse_pos = pygame.mouse.get_pos()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:
                    left_click_pressed = True
                    if current_screen == "home":
                        for name, button in difficulty_buttons.items():
                            if button.is_hovered():
                                difficulty = name
                                player_max_health = round(200 * difficulties[name][1])
                                reset_game_values()
                        if play_button.is_hovered():
                            current_screen = "game"
                            left_click_pressed = False
                    elif current_screen in ("gameover", "gamewon") and home_button.is_hovered():
                        current_screen = "home"
                        reset_game_values()
                    elif current_screen == "game":
                        for i, (name, button) in enumerate(upgrade_buttons.items()):
                            if button.is_hovered():
                                left_click_pressed = False
                                if name == "LOOT":
                                    pass # make loot upgrade (*=) its 30%, then remove this if so it can be bought
                                elif soul_count >= upgradeCost[i]:
                                    soul_count -= upgradeCost[i] # pay first, then make the next one cost more
                                    upgradeCost[i] += 2
                                    upgrades.append(name)
                                    if name == "DAMAGE":
                                        for weapon in weapons:
                                            weapon.damage *= (100 + upgrade_types[name]) / 100
                                    elif name == "HEALTH":
                                        player_max_health += upgrade_types[name]
                                        player_health += upgrade_types[name]
                                    elif name == "SPEED":
                                        player_speed += upgrade_types[name]

        keyPressed = pygame.key.get_pressed()

        # --- GAME LOGIC --- #
        if current_screen == "game":
            if not using_item:
                for i in range(len(hotbar)):
                    if i == 9:
                        key = pygame.K_0
                    else:
                        key = getattr(pygame, f"K_{i+1}")
                    if keyPressed[key]:
                        selected_slot = i
            selected_item = hotbar[selected_slot]
            if left_click_pressed and selected_item is not None and not using_item:
                if selected_item.item_type == "weapon":
                    active_item = selected_item
                    active_item.hit_enemies.clear()
                    attack_frame_index = 0
                    item_use_timer = 0
                    mouse_direction = pygame.Vector2(pygame.mouse.get_pos()) - pygame.Vector2(player_rect.center)
                    if mouse_direction.length_squared() > 0:
                        previous_angle = current_angle
                        attack_angle = -math.degrees(math.atan2(mouse_direction.y, mouse_direction.x)) - 90
                        current_angle = attack_angle % 360
                        target_angle = current_angle
                        using_item = True

            if using_item:
                sword_hitbox = active_item.get_hitbox(player_rect.center,current_angle)
                killedEnemies = damage_enemies_in_rect(sword_hitbox,enemies,damage=active_item.damage,current_block=current_block,player_pos=player_rect.center,souls=souls,already_hit=active_item.hit_enemies)
                if killedEnemies != 0: 
                    player_kills += killedEnemies
                item_use_timer += dt
                attack_frame_index = min(int(item_use_timer / active_item.attack_frame_duration),len(active_item.attack_frames) - 1)

                movement_direction = pygame.Vector2()
                moving = False

                player_image = player
                frame_index = 0
                animation_timer = 0
                item_bob = 0
                attack_duration = (len(active_item.attack_frames) * active_item.attack_frame_duration)
                if item_use_timer >= attack_duration:
                    using_item = False
                    current_angle = previous_angle
                    target_angle = previous_angle

                    active_item = None
                    attack_frame_index = 0
            else:
                if player_rect.centerx >= 800:
                    current_block = [current_block[0]+1,current_block[1]]
                    tilemap = choose_block(w_block_list, current_block, blocks_created)
                    player_rect.centerx = 166
                elif player_rect.centerx <= 160:
                    current_block = [current_block[0]-1,current_block[1]]
                    tilemap = choose_block(e_block_list, current_block, blocks_created)
                    player_rect.centerx = 794
                elif player_rect.centery >= 640:
                    current_block = [current_block[0],current_block[1]+1]
                    tilemap = choose_block(n_block_list, current_block, blocks_created)
                    player_rect.centery = 6
                elif player_rect.centery <= 0:
                    current_block = [current_block[0],current_block[1]-1]
                    tilemap = choose_block(s_block_list, current_block, blocks_created)
                    player_rect.centery = 636
            
                movement_direction = movement()
                moving = movement_direction.length() > 0
                player_image, frame_index, animation_timer, item_bob = update_animation(moving, dt, player_walk_frames, player,frame_index, animation_timer, frame_duration)

                if moving:
                    target_angle = -math.degrees(math.atan2(movement_direction.y, movement_direction.x)) - 90
                target_angle %= 360
                difference = (target_angle - current_angle + 180) % 360 - 180
                rotation_step = turn_speed * dt
                if abs(difference) <= rotation_step:
                    current_angle = target_angle
                else:
                    current_angle += rotation_step if difference > 0 else -rotation_step
                current_angle %= 360

            for soul in list(souls):
                if soul.current_block == current_block and soul.rect.colliderect(player_rect):
                    soul.kill() # removes it from the souls group
                    soul_count += 1

            bob_vector = pygame.Vector2(0, item_bob).rotate(-current_angle)
            item_center = pygame.Vector2(player_rect.center) + bob_vector

            rotated_player = pygame.transform.rotate(player_image, current_angle + 180)
            rotated_player_rect = rotated_player.get_rect(center = player_rect.center)

        if player_health <= 0:
            current_screen = "gameover"
        if keyPressed[pygame.K_h]:
            current_screen = "home"
        if blocksPassed > 100:
            current_screen = "gamewon"

        if current_screen == "game":
            render_game(dt)
        elif current_screen == "home":
            render_home()
        elif current_screen == "gameover":
            render_gameover()
        elif current_screen == "gamewon":
            render_gamewon()
        pygame.display.update()

if __name__ == "__main__":
    main()
