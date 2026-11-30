# 🐱 Kitty Garden

> A Little Cozy Adventure

![Status](https://img.shields.io/badge/status-in%20development-yellow)
![Python](https://img.shields.io/badge/Python-3.12-blue)
![Pygame](https://img.shields.io/badge/Pygame-planned-green)
![Platform](https://img.shields.io/badge/Platform-Windows%20%7C%20Linux-lightgrey)


## About the Project

Kitty Garden is a 2D side-scrolling
game cartoon  artwork,
magical gardens, collectible seeds,
and an expressive feline protagonist.

The project is developed with Python
and Pygame, applying software engineering
principles, object-oriented programming,
design patterns, and automated testing.

## Project Goals

- Apply object-oriented programming.
- Design a modular software architecture.
- Implement game mechanics using pygame.
- Apply appropriate design patterns.
- Store game scores using SQLite.
- Implement automated tests.
- Practice semantic versioning and Git workflows.
- Generate a Windows executable.

## Planned Features

- Interactive main menu.
- Player movement and sprite animations.
- Parallax scrolling backgrounds.
- Collectibles and collision detection.
- Health and scoring systems.
- Victory and defeat conditions.
- Endless round progression.
- SQLite high scores.
- Local multiplayer.

## Planned Technologies

- Python
- pygame
- SQLite
- Pytest
- PyInstaller
- Git and GitHub
- GitHub Actions
- StarUML

## Documentation

- [Game Design Document](docs/game-design.md)
- [Development Roadmap](docs/roadmap.md)
- [Software Requirements Specification](docs/requirements.md)
- [Development Environment Setup](docs/setup.md)
- [Game Loop Architecture](docs/game-loop.md)
- [Testing Strategy](docs/testing.md)
- [Art Direction](docs/art-direction.md)
- [ADR-001: Change Art Direction](docs/adr/001-change-art-direction.md)


## Development Status

Phase 01 — Game Concept and Design.

This project is currently in its planning phase.
A playable version is not available yet.


Phase 02 — Requirements Engineering.

The game concept and initial software requirements
have been documented.

The next phase is software modeling and architecture.

A playable version is not available yet.

Phase 03 — Game Core Implementation (Completed).

Implemented features:

- Modular Python package structure.
- Centralized game configuration.
- GameState enumeration.
- Object-oriented application lifecycle.
- Encapsulation and read-only properties.
- Application entry point.
- Initial automated unit tests.

The next phase introduces the graphical window,
event handling, and the main game loop.

A playable version is not available yet.

## Running the Project

Activate the virtual environment and run:

    python main.py

## Running Tests

Run the automated unit test suite:

    python -m unittest discover -s tests -v

The initial test suite validates:

- Initial game state.
- Initial running status.
- Application startup.
- Game state changes.
- Application shutdown.

## Current Features

- Pygame graphical window
- Application lifecycle management
- Main game loop
- Game state management
- Keyboard event handling
- State-based text rendering
- FPS monitoring
- Delta time management
- Controlled application shutdown
- Exception handling
- Automated unit testing

## Testing

The project currently includes 41 passing automated unit tests.

Run the complete test suite:

```bash
python -m unittest discover -s tests -v
```

The testing strategy uses Python's standard unittest and unittest.mock libraries.


## Academic Context

This project is being developed as part of the
Applied Programming Language course in a
Software Engineering degree program.