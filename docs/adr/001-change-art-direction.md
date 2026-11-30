# ADR-001: Change Art Direction

## Status

Accepted

## Date

2026-11-30

## Context

Kitty Garden was initially designed as a
cozy pixel art side-scrolling game.

During the asset selection phase, a new
visual direction was selected to improve
the project's aesthetic identity.

## Decision

Replace the pixel art style with
 2D Cartoon.

The game will retain its existing
side-scrolling perspective, gameplay
mechanics, and software architecture.

Graphical resources will use transparent
PNG files at runtime.

SVG files may be used as editable
source artwork.

## Reasons

- Improved visual flexibility.
- Smooth graphical presentation.
- Greater freedom in character design.
- Compatibility with vector artwork.
- Stronger visual identity.

## Technical Changes

- Adopt a 960 x 540 logical resolution.
- Use smooth image scaling when necessary.
- Preserve original sprite aspect ratios.
- Replace pixel art asset candidates.
- Adopt rounded typography.
- Review asset licensing.

## Preserved Components

- Game loop
- State management
- Delta time
- Event handling
- Controlled shutdown
- Existing automated tests
- Gameplay requirements
- Object-oriented architecture

## Consequences

Positive:

- Greater flexibility in asset dimensions.
- More opportunities for original artwork.
- Improved compatibility with vector design.

Negative:

- Previous asset candidates require revision.
- Larger graphical files may increase
  memory usage.
- Animation consistency requires validation.

## Implementation Status
 asset  integration.
