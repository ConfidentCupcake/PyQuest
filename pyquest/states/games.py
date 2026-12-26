"""All mini-games by name."""

from pyquest.states.crafts import CRAFTS
from pyquest.states.island import ISLAND
from pyquest.states.play import GAMES as CLASSICS

GAMES = CLASSICS | CRAFTS | ISLAND
