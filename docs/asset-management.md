## Game Integration

The Game class owns and manages an AssetManager
instance throughout the application lifecycle.

Font loading is delegated to the AssetManager
after Pygame initialization.

### Resource Lifecycle

1. Create the Game instance.
2. Create the AssetManager instance.
3. Initialize Pygame.
4. Create the graphical window.
5. Load and cache graphical resources.
6. Execute the game loop.
7. Release graphical references.
8. Clear the resource cache.
9. Shut down Pygame.

### Design Principles

- Single Responsibility Principle.
- Separation of concerns.
- Resource reuse.
- Encapsulation.
- Explicit lifecycle management.

### Custom Typography

Kitty Garden uses Fredoka for headings
and Nunito for informational text.

Fonts are loaded and cached through
the AssetManager.

When custom fonts are unavailable,
the application uses the default
Pygame font.

The implementation is validated through
automated tests covering font loading
and fallback behavior.

### Integration Validation

Six automated tests validate resource manager
initialization, font loading, cache cleanup,
and shutdown order.

Manual validation confirmed that three fonts
were cached during initialization and that
the cache was empty after application shutdown.