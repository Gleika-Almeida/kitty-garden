# Software Requirements Specification

## Document Information

| Field | Value |
| --- | --- |
| Project | Kitty Garden |
| Document | Software Requirements Specification |
| Version | 0.1 |
| Status | Draft |
| Phase | Requirements Engineering |

## 1. Purpose

This document defines the functional requirements,
non-functional requirements, business rules,
and technical constraints of Kitty Garden.

## 2. Product Scope

Kitty Garden is a cozy 2D side-scrolling game
focused on collecting magical seeds, overcoming
obstacles, and restoring an enchanted garden.

The game provides continuous round progression
without a predetermined final level.

## 3. Functional Requirements

| ID | Requirement |  
| --- | --- |  
| RF01 | Display the main menu.  |
| RF02 | Allow keyboard menu navigation. | 
| RF03 | Allow starting a single-player game. |  
| RF04 | Allow horizontal player movement. | 
| RF05 | Allow the player to jump. | 
| RF06 | Allow magical seed collection. |  
| RF07 | Present obstacles during gameplay. |  
| RF08 | Detect relevant entity collisions. |  
| RF09 | Manage player lives. |  
| RF10 | Calculate game scores. |  
| RF11 | Control the round timer. |  
| RF12 | Detect and display victory. |  
| RF13 | Detect and display defeat. |  
| RF14 | Allow restarting a game. |  
| RF15 | Display gameplay information through the HUD. |  
| RF16 | Allow exiting the application. |  
| RF17 | Display control instructions on the main menu. |  
| RF18 | Allow pausing and resuming gameplay. |  
| RF19 | Allow continuous round progression. |  
| RF20 | Store game scores in the database. |  
| RF21 | Display a high scores ranking. | 
| RF22 | Play background music and sound effects. |  
| RF23 | Display parallax scrolling backgrounds. |  
| RF24 | Support local cooperative multiplayer. |  
| RF25 | Support local competitive multiplayer. |  
| RF26 | Allow audio volume configuration. |  

## 4. Non-Functional Requirements
| ID | Category | Requirement |
| --- | --- | --- |
| RNF01 | Performance | Target 60 FPS and maintain an average of at least 55 FPS during a 60-second benchmark on the reference environment. |
| RNF02 | Portability | Support Ubuntu and 64-bit Windows. |
| RNF03 | Usability | Allow starting a game using only the keyboard. |
| RNF04 | Maintainability | Organize source code into modules with defined responsibilities. |
| RNF05 | Accessibility | Avoid using color as the only indicator of essential game states. |
| RNF06 | Reliability | Report resource loading errors without silently terminating. |
| RNF07 | Data integrity | Use transactions for score persistence operations. |
| RNF08 | Compatibility | Resolve resource paths independently of the working directory. |
| RNF09 | Testability | Allow core game rules to be tested without opening a graphical window. |
| RNF10 | Display | Use an initial logical resolution of 960x540 pixels. |
| RNF11 | Offline operation | Allow gameplay without an internet connection. |
| RNF12 | Recoverability | Preserve saved scores after normal application termination. |

## 5. Business Rules

| ID | Rule |
| --- | --- |
| RN01 | Each round starts with three lives. |
| RN02 | The maximum number of lives is three. |
| RN03 | A valid obstacle collision removes one life. |
| RN04 | Damage triggers one second of temporary invulnerability. |
| RN05 | Each magical seed grants ten points. |
| RN06 | The first round requires ten magical seeds. |
| RN07 | Each round initially lasts 60 seconds. |
| RN08 | Victory occurs when the collection goal is achieved before defeat. |
| RN09 | Defeat occurs when all lives are lost or the timer expires before the goal is achieved. |
| RN10 | Victory allows the player to start another round. |
| RN11 | Difficulty increases within predefined limits. |
| RN12 | Score accumulates across rounds in the same session. |
| RN13 | Completed sessions must have their scores saved when persistence is available. |
| RN14 | Starting a new session resets the score and round number. |
| RN15 | Pausing freezes the timer and entity movements. |
| RN16 | Collected items cannot grant rewards more than once. |
| RN17 | Round collection goals must be achievable within the available time. |
| RN18 | Defeat takes priority when victory and defeat occur in the same update cycle. |

## 6. Technical Constraints

| ID | Constraint |
| --- | --- |
| RT01 | Use Python as the main programming language. |
| RT02 | Use Pygame for graphics, events, and audio. |
| RT03 | Use SQLite for score persistence. |
| RT04 | Apply object-oriented programming. |
| RT05 | Use Git for version control. |
| RT06 | Distribute the demo as a Windows executable, including the necessary resources. |
| RT07 | Use external assets with compatible licenses. |

## 7. Scope Boundaries

The initial version will focus on single-player
gameplay and continuous round progression.

Local multiplayer, additional environments,
and advanced visual effects are extensions.

Online multiplayer, open-world
gameplay.