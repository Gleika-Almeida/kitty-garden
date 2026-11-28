# Development Environment Setup

## Document Information

| Field | Value |
| --- | --- |
| Project | Kitty Garden |
| Version | 0.1 |
| Phase | Project Setup |

## 1. Prerequisites

- Python 3.12
- Git
- PyCharm
- Linux or Windows

## 2. Clone the Repository

    git clone git@github.com:Gleika-Almeida/kitty-garden.git
    cd kitty-garden

## 3. Create the Virtual Environment

### Linux

    python3 -m venv .venv

### Windows

    python -m venv .venv

## 4. Activate the Virtual Environment

### Linux

    source .venv/bin/activate

### Windows CMD

    .venv\Scripts\activate.bat

## 5. Install Dependencies

    python -m pip install -r requirements.txt

## 6. Verify Pygame Installation

    python -c "import pygame; print(pygame.version.ver)"

## 7. Dependency Management

Project dependencies are registered in
the requirements.txt file.

## 8. Platform Compatibility

The project is developed on Ubuntu and
targets both Linux and Windows.

Platform-independent resource paths will
be used throughout the application.

## 9. Windows Distribution

The Windows executable will be generated
in a Windows build environment using
PyInstaller and GitHub Actions.