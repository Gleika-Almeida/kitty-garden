# Game Design Document — Kitty Garden

## Document Information

| Field | Value |
| --- | --- |
| Project | Kitty Garden |
| Document | Game Design Document |
| Version | 0.1 |
| Status | Draft |
| Genre | Cozy Adventure |
| Art Style | Cozy Pixel Art |

## 1. Game Overview

Kitty Garden is a 2D side-scrolling adventure
game focused on exploration, collecting items,
and overcoming natural obstacles.

The game provides a relaxing and accessible
experience with progressive challenges.

## 2. Story

A little cat named Kitty must recover magical
seeds scattered throughout an enchanted garden.

By collecting these seeds, Kitty restores
flowers and brings life back to the garden.

## 3. Game Design Pillars

- Cozy experience.
- Simple gameplay.
- Endless progression.
- Consistent visual identity.

## 4. Core Gameplay Loop

1. Explore the garden.
2. Collect magical seeds.
3. Avoid obstacles.
4. Complete the round objective.
5. Restore the garden.
6. Start a new round.

## 5. Player Controls

| Input | Action |
| --- | --- |
| Left Arrow | Move left |
| Right Arrow | Move right |
| Space | Jump |
| Escape | Pause or resume |
| Enter | Confirm selection |
| Up / Down | Navigate menu |

## 6. Game Entities

### Player

Kitty is the main playable character.

### Collectibles

| Item | Reward |
| --- | --- |
| Magic Seed | 10 points |
| Magic Flower | 25 points |
| Golden Star | 50 points |
| Heart | Restore one life |

### Obstacles

- Rocks.
- Fallen logs.
- Thorn bushes.
- Moving creatures.

## 7. Game Rules

- The player starts each round with three lives.
- The maximum number of lives is three.
- A valid obstacle collision removes one life.
- Each magical seed grants ten points.
- The first round requires ten magical seeds.
- The initial round duration is 60 seconds.
- A round is won when its collection goal is met.
- A round is lost when all lives are lost or the
  timer expires before the goal is reached.
- Each completed round unlocks another round.
- Difficulty increases within predefined limits.
- Score accumulates throughout the current session.
- Pausing freezes the game timer and entities.

## 8. Game States

- MENU
- PLAYING
- PAUSED
- VICTORY
- DEFEAT
- SCORES
- EXIT

## 9. Game Modes

### Single Player

One player completes the garden objectives.

### Cooperative Mode

Two local players work together to complete
shared objectives.

### Competitive Mode

Two local players compete for the highest score.

Multiplayer modes are planned extensions.

## 10. Visual Direction

- Cozy Pixel Art.
- Pastel colors.
- Animated cat sprites.
- Natural environments.
- Parallax scrolling backgrounds.

## 11. Audio Direction

- Relaxing background music.
- Jump sound effects.
- Collection sound effects.
- Victory and defeat feedback.
- Natural ambient sounds.

## 12. Technical Overview

- Programming language: Python.
- Game library: Pygame.
- Database: SQLite.
- Development IDE: PyCharm.
- Target resolution: 960x540.
- Target frame rate: 60 FPS.
- Target platforms: Linux and Windows.

## 13. Minimum Viable Product

- Interactive menu with control instructions.
- One playable character.
- One playable environment.
- Movement and jumping.
- Collectibles.
- Obstacles and collision detection.
- Lives and scoring.
- Victory and defeat conditions.
- Restart functionality.

## 14. Future Features

- Endless round progression.
- SQLite score persistence.
- Local multiplayer.
- Additional environments.
- Audio settings.

## 15. Out of Scope

- Online multiplayer.
- Open world.
- Microtransactions.
- Cloud services.

## 16. Distribution

The game will be developed on Linux.

The Windows executable will be generated
in a Windows build environment and distributed
with the required game assets.

## 17. Asset Licensing

All external assets must be reviewed for
license compatibility before inclusion.

Asset authors and licenses will be documented
in the CREDITS.md file.

## 18. Design Validation

All initial gameplay values are provisional
and must be validated through playtesting.