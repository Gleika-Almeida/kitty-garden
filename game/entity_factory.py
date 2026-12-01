"""Factory for game entities."""

from game.entities.player import Player
from game.entities.collectible import Collectible
from game.entities.obstacle import Obstacle


class EntityFactory:
    """Centralizes entity creation."""

    @staticmethod
    def create(entity_type, **kwargs):

        if entity_type == "player":
            return Player(**kwargs)

        if entity_type == "collectible":
            return Collectible(**kwargs)

        if entity_type == "obstacle":
            return Obstacle(**kwargs)

        raise ValueError(
            f"Unknown entity type: {entity_type}"
        )