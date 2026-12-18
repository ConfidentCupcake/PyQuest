"""Shared test setup. pytest reads this file before it imports any test module."""
import os

# Tests never open a real window: SDL's "dummy" video driver draws into memory only.
# SDL reads this when the display starts, so it has to be set before any test runs.
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")