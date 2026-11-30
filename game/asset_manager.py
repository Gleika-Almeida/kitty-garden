"""Centralized management of graphical resources."""

from pathlib import Path

import pygame

from game.settings import ASSETS_DIR


class AssetManager:
    """Loads and caches graphical resources."""

    def __init__(self) -> None:

        # Cache de imagens
        self._images: dict[
            tuple[Path, tuple[int, int] | None],
            pygame.Surface
        ] = {}

        # Cache de fontes
        self._fonts: dict[
            tuple[Path | None, int],
            pygame.font.Font
        ] = {}

    def _resolve_path(self, path: Path) -> Path:
        """Resolves an asset path."""

        # Resolve caminhos relativos à pasta de assets
        if not path.is_absolute():
            path = ASSETS_DIR / path

        # Normaliza o caminho
        return path.resolve()

    def load_image(
        self,
        path: Path,
        size: tuple[int, int] | None = None
    ) -> pygame.Surface:
        """Loads and caches an image."""

        # Valida as dimensões solicitadas
        if size is not None:
            if size[0] <= 0 or size[1] <= 0:
                raise ValueError(
                    "Image dimensions must be positive."
                )

        # Resolve o caminho do recurso
        resolved_path = self._resolve_path(path)

        # Cria uma chave única para a imagem
        cache_key = (resolved_path, size)

        # Retorna uma imagem já armazenada
        if cache_key in self._images:
            return self._images[cache_key]

        # Verifica a existência do arquivo
        if not resolved_path.is_file():
            raise FileNotFoundError(
                f"Image not found: {resolved_path}"
            )

        # Carrega a imagem preservando a transparência
        image = pygame.image.load(
            str(resolved_path)
        ).convert_alpha()

        # Redimensiona quando solicitado
        if size is not None:
            image = pygame.transform.smoothscale(
                image,
                size
            )

        # Armazena a imagem no cache
        self._images[cache_key] = image

        return image

    def load_font(
        self,
        path: Path | None,
        size: int
    ) -> pygame.font.Font:
        """Loads and caches a font."""

        # Valida o tamanho da fonte
        if size <= 0:
            raise ValueError(
                "Font size must be positive."
            )

        resolved_path = None

        # Resolve o caminho de uma fonte personalizada
        if path is not None:
            resolved_path = self._resolve_path(path)

        # Cria a chave do cache
        cache_key = (resolved_path, size)

        # Reutiliza uma fonte já carregada
        if cache_key in self._fonts:
            return self._fonts[cache_key]

        # Verifica a existência da fonte personalizada
        if resolved_path is not None:
            if not resolved_path.is_file():
                raise FileNotFoundError(
                    f"Font not found: {resolved_path}"
                )

        # Carrega a fonte padrão ou personalizada
        font = pygame.font.Font(
            str(resolved_path)
            if resolved_path is not None
            else None,
            size
        )

        # Armazena a fonte no cache
        self._fonts[cache_key] = font

        return font

    def image_count(self) -> int:
        """Returns the number of cached images."""

        return len(self._images)

    def font_count(self) -> int:
        """Returns the number of cached fonts."""

        return len(self._fonts)

    def clear_cache(self) -> None:
        """Clears all cached resources."""

        # Remove as referências armazenadas
        self._images.clear()
        self._fonts.clear()