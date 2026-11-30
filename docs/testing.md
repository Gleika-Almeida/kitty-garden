# Testing Strategy

## Overview

Kitty Garden uses automated unit testing to validate application behavior, detect regressions, and improve software reliability.

## Testing Tools

- Python unittest
- unittest.mock
- Pygame event simulation

## Testing Principles

- Arrange, Act, Assert (AAA)
- Test isolation
- Deterministic execution
- Regression testing
- Positive and negative testing
- Dependency mocking

## Test Organization

| Test Module | Responsibility | Tests |
|---|---|---:|
| test_game.py | Application lifecycle | 9 |
| test_game_events.py | Events and state transitions | 14 |
| test_game_loop.py | Game loop and time management | 11 |
| test_main.py | Entry point and exception handling | 7 |
| Total | Automated unit tests | 41 |

## Running Tests

Run the complete test suite:

```bash
python -m unittest discover -s tests -v
```

Run individual test modules:

```bash
python -m unittest tests.test_game -v
python -m unittest tests.test_game_events -v
python -m unittest tests.test_game_loop -v
python -m unittest tests.test_main -v
```

## Mocking Strategy

External dependencies are replaced with controlled test doubles to avoid opening graphical windows and relying on real-time execution.

Mocked dependencies include:

- Pygame initialization
- Graphical resources
- Event queues
- Frame clocks
- Rendering methods
- Application entry point dependencies

## Regression Testing

Regression tests protect previously corrected behavior, including:

- Duplicate game initialization
- Incorrect state transitions
- Missing shutdown behavior
- Unhandled keyboard interruptions
- Excessive delta time values

## Validation Results

Validation date: 2026-11-29

- Total tests: 41
- Passed: 41
- Failures: 0
- Errors: 0

## Testing Limitations

Passing unit tests does not guarantee complete code coverage or the absence of defects.

Visual validation, gameplay integration testing, performance testing, and code coverage analysis will be introduced in future development stages.

## Asset Path Configuration Tests

The asset path configuration is validated
through 11 automated unit tests.

### Validation Scope

- Absolute project paths.
- Project root identification.
- Public and local asset separation.
- Character directory configuration.
- Font directory configuration.
- Audio directory configuration.
- License directory configuration.
- Consistent use of pathlib.Path.

### Testing Strategy

Tests validate path configuration without
requiring optional external assets.

Local assets are not required to execute
the automated test suite.

This approach improves portability,
test isolation, and reproducibility.

## Game Asset Integration Tests

Six automated tests validate the interaction
between Game and AssetManager.

### Validation Scope

- AssetManager initialization.
- Instance reuse.
- Font loading delegation.
- Font reference assignment.
- Cache cleanup.
- Resource shutdown order.

### Execution

```bash
python -m unittest tests.test_game_assets -v
```

### Manual Validation

- Cached fonts after initialization: 3
- Cached images after initialization: 0
- Cached fonts after shutdown: 0
- Cached images after shutdown: 0
- Shutdown state: EXIT

### Execution

```bash
python -m unittest tests.test_asset_paths -v
```

### Expected Result

- Asset path tests: 11
- Total project tests: 68

