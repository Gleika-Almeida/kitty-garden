"""SQLite repository for game scores."""

import sqlite3

from contextlib import closing
from pathlib import Path

from game.settings import DATABASE_PATH


class ScoreRepository:
    """Manages persistent game scores."""

    def __init__(
        self,
        database_path: Path = DATABASE_PATH
    ) -> None:

        self._database_path = database_path

        # Cria o diretório do banco de dados
        self._database_path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        # Inicializa o banco de dados
        self._initialize_database()

    def _connect(self) -> sqlite3.Connection:
        """Creates a database connection."""

        return sqlite3.connect(
            self._database_path
        )

    def _initialize_database(self) -> None:
        """Creates the score table."""

        with closing(self._connect()) as connection:

            with connection:

                connection.execute("""
                    CREATE TABLE IF NOT EXISTS scores (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        score INTEGER NOT NULL,
                        seeds INTEGER NOT NULL,
                        lives INTEGER NOT NULL,
                        result TEXT NOT NULL,
                        played_at TEXT NOT NULL
                            DEFAULT CURRENT_TIMESTAMP
                    )
                """)

    def save_score(
        self,
        score: int,
        seeds: int,
        lives: int,
        result: str
    ) -> None:
        """Stores a completed round."""

        # Insere os resultados da partida
        with closing(self._connect()) as connection:

            with connection:

                connection.execute("""
                    INSERT INTO scores (
                        score,
                        seeds,
                        lives,
                        result
                    )
                    VALUES (?, ?, ?, ?)
                """, (
                    score,
                    seeds,
                    lives,
                    result
                ))

    def get_top_scores(
        self,
        limit: int = 5
    ) -> list[tuple]:
        """Returns the highest scores."""

        # Consulta as melhores pontuações
        with closing(self._connect()) as connection:

            cursor = connection.execute("""
                SELECT
                    score,
                    seeds,
                    lives,
                    result,
                    played_at
                FROM scores
                ORDER BY
                    score DESC,
                    lives DESC,
                    id ASC
                LIMIT ?
            """, (limit,))

            return cursor.fetchall()