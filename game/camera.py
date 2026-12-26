"""Horizontal camera for a side-scrolling world."""


class Camera:
    """Follows a target inside a bounded world with a horizontal dead zone."""

    def __init__(
        self,
        world_width: int,
        viewport_width: int,
        left_ratio: float = 0.28,
        right_ratio: float = 0.42
    ) -> None:
        if viewport_width <= 0 or world_width < viewport_width:
            raise ValueError("World width must be at least the viewport width.")
        if not 0 <= left_ratio <= right_ratio <= 1:
            raise ValueError("Invalid camera dead zone.")

        self._max_x = world_width - viewport_width
        self._left = viewport_width * left_ratio
        self._right = viewport_width * right_ratio
        self._x = 0.0

    @property
    def x(self) -> int:
        """Returns the current viewport offset in world pixels."""
        return round(self._x)

    def follow(self, target_x: float) -> None:
        """Moves the viewport only when the target leaves the dead zone."""
        position = target_x - self._x

        # A câmera acompanha o gatinho para a direita e para a esquerda.
        if position > self._right:
            self._x = target_x - self._right
        elif position < self._left:
            self._x = target_x - self._left

        # Nunca mostra regiões fora dos limites do mundo.
        self._x = max(0.0, min(self._x, self._max_x))

    def world_to_screen_x(self, world_x: float) -> int:
        """Converts a horizontal world coordinate to a screen coordinate."""
        return round(world_x - self.x)
