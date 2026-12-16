from scripts.enemy import Enemy

class FastEnemy(Enemy):
    def __init__(self, x, y, idle_image, walk_frames, attack_frames):
        super().__init__(x, y,idle_image,walk_frames,attack_frames=attack_frames,
            speed=3.5,
            max_health=60,
            attack_damage=10,
            attack_range=65,
            attack_cooldown=0.7)
