import sys
from importlib.metadata import version

import pygame

print('Python', sys.version.split()[0])
print('pygame-ce', version('pygame-ce'), '| SDL', '.'.join(map(str, pygame.get_sdl_version())))
print('This is pygame-ce:', hasattr(pygame, 'IS_CE'))
