from scripts.enemy import Enemy

class FastEnemy(Enemy):
    def __init__(self, x, y, idle_image, walk_frames, attack_frames):
        super().__init__(x, y,idle_image,walk_frames,attack_frames=attack_frames,
            speed=4,
            max_health=60,
            knockback_resistance=1.5,
            #soulAmount=1,
            attack_damage=10,
            attack_range=45,
            attack_cooldown=0.7)

class TankEnemy(Enemy):
    def __init__(self, x, y, idle_image, walk_frames, attack_frames):
        super().__init__(x, y,idle_image,walk_frames,attack_frames=attack_frames,
            speed=1,
            max_health=200,
            knockback_resistance=0.2,
            #soulAmount=2,
            attack_damage=20,
            attack_range=70,
            attack_cooldown=2)
