"""Unit tests for score persistence."""

import unittest

from pathlib import Path
from tempfile import TemporaryDirectory

from game.database.score_repository import ScoreRepository


class TestScoreRepository(unittest.TestCase):
    """Tests the SQLite score repository."""

    def setUp(self):
        # Cria um diretório temporário para os testes
        self.directory = TemporaryDirectory()

        self.addCleanup(self.directory.cleanup)

        self.database_path = (
            Path(self.directory.name) / "test.db"
        )

        self.repository = ScoreRepository(
            self.database_path
        )

    def test_database_is_created(self):
        # Verifica a criação do banco
        self.assertTrue(
            self.database_path.is_file()
        )

    def test_empty_database(self):
        # Verifica se o banco começa vazio
        self.assertEqual(
            self.repository.get_top_scores(),
            []
        )

    def test_save_score(self):
        # Verifica o registro de uma partida
        self.repository.save_score(
            100, 10, 2, "VICTORY"
        )

        scores = self.repository.get_top_scores()

        self.assertEqual(len(scores), 1)

        self.assertEqual(
            scores[0][:4],
            (100, 10, 2, "VICTORY")
        )

    def test_scores_are_sorted(self):
        # Verifica a ordenação por pontuação
        self.repository.save_score(
            30, 3, 0, "DEFEAT"
        )

        self.repository.save_score(
            100, 10, 2, "VICTORY"
        )

        scores = self.repository.get_top_scores()

        self.assertEqual(scores[0][0], 100)
        self.assertEqual(scores[1][0], 30)

    def test_data_persists(self):
        # Verifica a persistência dos dados
        self.repository.save_score(
            80, 8, 0, "DEFEAT"
        )

        new_repository = ScoreRepository(
            self.database_path
        )

        scores = new_repository.get_top_scores()

        self.assertEqual(scores[0][0], 80)

    def test_ranking_limit(self):
        # Verifica o limite de registros do ranking
        for index in range(7):

            self.repository.save_score(
                index * 10,
                index,
                0,
                "DEFEAT"
            )

        scores = self.repository.get_top_scores()

        self.assertEqual(len(scores), 5)

    def test_tie_break_by_lives(self):
        # Verifica o desempate por vidas restantes
        self.repository.save_score(
            100, 10, 1, "VICTORY"
        )

        self.repository.save_score(
            100, 10, 3, "VICTORY"
        )

        scores = self.repository.get_top_scores()

        self.assertEqual(scores[0][2], 3)
        self.assertEqual(scores[1][2], 1)


if __name__ == "__main__":
    unittest.main()