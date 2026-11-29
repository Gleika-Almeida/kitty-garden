"""Entry point for the Kitty Garden application."""

from game.game import Game


def main() -> None:
    """Creates and starts the game."""

    # Cria uma instância da classe Game
    game = Game()

    try:
        # Inicia a aplicação
        game.run()

    except KeyboardInterrupt:
        # Trata a interrupção pelo usuário
        print("\nGame interrupted by the user.")

    finally:
        # Garante a execução da rotina de encerramento
        game.quit()


if __name__ == "__main__":
    main()