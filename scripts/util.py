import os, pygame

BASE_IMG_PATH = 'data/images/'

def load_image(path):
    img = pygame.image.load(BASE_IMG_PATH + path).convert()
    img.set_colorkey((0, 0, 0))
    return img

FRAME_NUMBERS = ['one', 'two', 'three', 'four', 'five', 'six']

def load_frames(path, count, size):
    # load_frames('extras/axe_attack', 6, (141, 141)) loads axe_attack_one.png to axe_attack_six.png
    frames = []
    for number in FRAME_NUMBERS[:count]:
        frames.append(pygame.transform.scale(load_image(f'{path}_{number}.png'), size))
    return frames

BASE_FONT_PATH = 'data/fonts/'

def load_font(size, bold=False):
    # Load the font from a file in the game folder. SysFont looks for fonts
    # installed on the computer, and a browser has none, so text vanished
    # in the web build.
    file_name = 'LiberationSans-Bold.ttf' if bold else 'LiberationSans-Regular.ttf'
    return pygame.font.Font(BASE_FONT_PATH + file_name, size)
