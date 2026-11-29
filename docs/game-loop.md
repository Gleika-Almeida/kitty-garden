# Game Loop Architecture

## Overview

The Kitty Garden game loop is responsible for processing events, updating game logic, rendering frames, and managing the application lifecycle.

## Application Lifecycle

1. Create the Game instance.
2. Initialize Pygame and graphical resources.
3. Start the main game loop.
4. Process user input and application events.
5. Update game logic.
6. Render the current frame.
7. Handle shutdown requests.
8. Release application resources.

## Frame Rate Management

The application targets 60 frames per second using pygame.time.Clock.

Delta time is calculated in seconds and limited to 0.1 seconds to reduce excessive simulation steps.

## State Management

Currently implemented states:

- MENU
- PLAYING
- PAUSED
- EXIT

VICTORY, DEFEAT, and SCORES are reserved for future increments.

## Keyboard Controls

| Key | Action |
| --- | --- |
| Enter | Start the game |
| Escape | Pause or resume |
| M | Return to the main menu |
| Window close | Request application shutdown |

## Controlled Shutdown

The request_exit() method stops the game loop and changes the application state to EXIT.

The quit() method releases Pygame resources and clears graphical references.

The application entry point uses try, except, and finally to handle keyboard interruptions and ensure resource cleanup.

## Automated Testing

The current test suite contains 41 passing unit tests covering:

- Application lifecycle: 9 tests
- Events and state transitions: 14 tests
- Game loop and delta time: 11 tests
- Entry point and exception handling: 7 tests

Tests use unittest and unittest.mock to isolate dependencies and avoid opening real graphical windows.

## Current Limitations

Gameplay entities, collision detection, animations, persistent storage, and complete menu screens are not implemented yet.

## Game Loop Flow

```mermaid
flowchart TD
    A[Create Game Instance] --> B[Initialize Resources]
    B --> C[Calculate Delta Time]
    C --> D[Handle Events]
    D --> E{Exit Requested?}
    E -->|No| F[Update Game Logic]
    F --> G[Render Frame]
    G --> C
    E -->|Yes| H[Exit Game Loop]
    H --> I[Release Resources]
    I --> J[Application Closed]
```
