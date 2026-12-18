"""
Check that this environment can run and test PyQuest.

Run it from the project folder: python -m tools.check_setup
It prints what it found and exits with 1 when something is missing.
"""
import os
import sys
from importlib.metadata import PackageNotFoundError, version

os.environ.setdefault('PYGAME_HIDE_SUPPORT_PROMPT', '1') # must happen before pygame is imported

MIN_PYTHON = (3, 12)
PACKAGES = ('pygame-ce', 'pygame', 'pytest', 'ruff')

def installed(distribution: str) -> str | None:
    """The installed version of a package from PyPI, or None when it is not installed."""
    try:
        return version(distribution)
    except PackageNotFoundError:
        return None
    

def check() -> list[str]:
    """Everything that is wrong, as sentence. An empty list means the setup is fine."""
    problems = []
    if sys.version_info < MIN_PYTHON:
        problems.append(f'Python {MIN_PYTHON[0]}.{MIN_PYTHON[1]} or newer is needed.')
    if installed('pygame-ce') is None:
        problems.append('pygame-ce is missing: pip install -r requirements.txt')
    if installed('pygame') is not None:
        problems.append('The original pygame is installed as well. Both packages contain "pygame", so they '
                        'overwrite each other: pip uninstall pygame pygame-ce, then pip install pygame-ce.')
    for tool in ('pytest', 'ruff'):
        if installed(tool) is None:
            problems.append(f'{tool} is missing: pip install -r requirements-dev.txt')
    return problems
            

def main() -> int:
    print(f"{'Python':<10} {sys.version.split()[0]}  ({sys.executable})")
    for name in PACKAGES:
        print(f"{name:<10} {installed(name) or '-'}")
    try:
        import pygame
    except ImportError as error:
        print(f"{'SDL':<10} -  (import pygame failed: {error})")
    else:
        print(f"{'SDL':<10} {'.'.join(map(str, pygame.get_sdl_version()))}")
    problems = check()
    for problem in problems:
        print("PROBLEM:", problem)
    print("Setup OK." if not problems else f"{len(problems)} problem(s) found.")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())