import pygame, csv, os
from scripts.util import load_image


class Tile(pygame.sprite.Sprite):
    def __init__(self, image, x, y, tile_num):
        super().__init__()
        self.image = load_image(image)
        self.image = pygame.transform.scale(self.image, (64, 64))
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y
        self.collision = tile_num in [1, 2, 3, 4, 5, 6, 8, 9, 10, 12, 13, 14]
        self.tile_num = tile_num

    def draw(self, surface):
        surface.blit(self.image, self.rect)

class TileMap:
    def __init__(self, filename):
        self.collision_tiles = []
        self.tile_size = 64
        self.start_x = 0
        self.start_y = 0
        self.tiles = self.load_tiles(filename)
        self.map_surface = pygame.Surface((self.map_w, self.map_h))
        self.map_surface.set_colorkey((0, 0, 0))
        self.load_map()
        self.pathfinding_grid = self.create_pathfinding_grid()
        self.lighting_grid = self.create_lighting_grid()

    def draw_map(self, surface):
        surface.blit(self.map_surface, (160, 0)) # change for tilemap location

    def load_map(self):
        for tile in self.tiles:
            tile.draw(self.map_surface)

    def read_csv(self, filename):
        map_data = []
        with open(filename, newline='') as data:
            reader = csv.reader(data, delimiter=',')
            for row in reader:
                map_data.append(row)
        return map_data

    def load_tiles(self, filename):
        tiles = []
        map_data = self.read_csv(filename)
        
        for y, row in enumerate(map_data):
            for x, tile in enumerate(row):
                tile_num = int(tile)

                if tile_num == 0:
                    self.start_x = x * self.tile_size
                    self.start_y = y * self.tile_size

                current_tile = Tile(f'tiles/{tile_num}.png', x * self.tile_size, y * self.tile_size, tile_num)
                tiles.append(current_tile)
                if current_tile.collision:
                    collision_rect = current_tile.rect.copy()
                    collision_rect.x += 160 # change for tilemap collision location
                    self.collision_tiles.append(collision_rect)

        self.map_w, self.map_h = len(map_data[0]) * self.tile_size, len(map_data) * self.tile_size
        return tiles

    def create_pathfinding_grid(self):
        grid = []
        map_width = self.map_w // self.tile_size
        map_height = self.map_h // self.tile_size
    
        for y in range(map_height):
            row = []
            for x in range(map_width):
                tile = self.tiles[y * map_width + x]
                if tile.collision:
                    row.append(1)
                else:
                    row.append(0)
            grid.append(row)
        return grid

    def create_lighting_grid(self):
            grid = []
            map_width = self.map_w // self.tile_size
            map_height = self.map_h // self.tile_size
        
            for y in range(map_height):
                row = []
                for x in range(map_width):
                    tile = self.tiles[y * map_width + x]
                    if tile.tile_num == 5:
                        row.append(1)
                    else:
                        row.append(0)
                grid.append(row)
            print(grid)
            return grid



