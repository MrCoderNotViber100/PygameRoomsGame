import pygame

def damage_enemies_in_rect(hitbox, enemies, damage, current_block, player_pos, souls, already_hit=None, max_targets=None):
    killedEnemies = 0
    hit_enemies = []
    player_block = current_block
    
    for enemy in list(enemies):
        if not enemy.rect.colliderect(hitbox):
            continue
        if already_hit is not None and enemy in already_hit:
            continue
        if enemy.current_block != player_block:
            continue
        killed = enemy.take_damage(damage) # 1 if that hit killed it, otherwise 0
        killedEnemies += killed
        if killed:
            enemy.dropSouls(souls)
        direction = pygame.Vector2(player_pos) - pygame.Vector2(enemy.rect.center)
        if direction.length() > 0:
            enemy.knockback = -direction / 10 * enemy.knockback_resistance
        hit_enemies.append(enemy)
        
        if already_hit is not None:
            already_hit.add(enemy)
        if max_targets is not None and len(hit_enemies) >= max_targets:
            break
    return killedEnemies
