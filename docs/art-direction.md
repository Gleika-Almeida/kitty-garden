# Art Direction

## 1. Overview

Kitty Garden is a cozy 2D side-scrolling
game set in a magical garden.

## 2. Artistic Pillars

- Expressiveness
- Readability
- Visual consistency

## 3. Visual Identity

| Property | Specification |
|---|---|
| Art style |2D Cartoon Vector |
| Perspective | Side-scrolling |
| Environment | Magical garden |
| Shapes | Organic and rounded |
| Outlines | Smooth and consistent |
| Animation | Fluid and expressive |


## 4. Technical Specifications

| Property | Proposed Value |
|---|---|
| Window resolution | 960 x 540 |
| Logical resolution | 960 x 540 |
| Aspect ratio | 16:9 |
| Player bounding area | 96 x 96 px |
| Collectible size | 32 x 32 px |
| Base tile size | 64 x 64 px |
| Runtime image format | PNG |
| Editable artwork | SVG or PNG |
| Transparency | Alpha channel |
| Image scaling | Smooth scaling |
| Target frame rate | 60 FPS |

Asset dimensions must be validated
before implementation.

Original aspect ratios must be preserved.

## 5. Character Design

Kitty is a small and expressive cat.

### 6. Visual Characteristics

- Rounded silhouette
- Side-view orientation
- Consistent proportions

### Required Animations

- Idle
- Run
- Jump
- Fall
- Hurt

## 7. Collectible Design

Magic seeds are the primary collectibles.

They should include:

- Recognizable silhouettes
- Soft magical effects

## 8. Obstacle Design

Potential obstacles include:

- Mossy rocks
- Fallen logs
- Thorn bushes

The MVP will prioritize one obstacle type.

## 9. Environment Design

The environment uses multiple layers
to create visual depth.

| Layer | Proposed Parallax Factor |
|---|---:|
| Sky | 0.00 |
| Distant landscape | 0.15 |
| Forest | 0.40 |
| Ground | 1.00 |

## 10. User Interface

The HUD should display:

- Remaining lives
- Collected seeds
- Round timer
- Current score

## 11. Typography

- Fredoka: headings and branding.
- Nunito: menus and informational text.

## 13. Asset Acceptance Criteria

- Compatible cartoon art style.
- Consistent proportions and outlines.
- Suitable image resolution.
- Transparent backgrounds when required.
- Compatible animation structure.
- Verified usage and distribution license.
- Documented attribution when required.

## 14. Architectural Constraints

Asset loading must be centralized
through the AssetManager.

Gameplay logic must remain independent
of graphical asset dimensions.

Collision boundaries must be defined
separately from visual sprite boundaries.

## 15. Document Status

- Version: 2.0
- Updated: 2026-11-30
- Status: Accepted art direction

See ADR-001 for the rationale behind
the visual style change.
