"""Tests for Wordle game."""

import json
import os
import tempfile
import shutil
from unittest.mock import patch

import pytest

from wordle_game import (
    WordleGame, get_feedback, get_daily_word, get_random_word,
    format_feedback, format_feedback_simple, GREEN, YELLOW, GRAY, RESET,
    MAX_ATTEMPTS, WORD_LENGTH,
)
from words import get_words, is_valid_word
from storage import record_game, get_stats, load_scores, save_scores


# Valid 5-letter words for testing (all in the word bank)
VALID_WORD_A = "crane"  # does not match "apple"
VALID_WORD_B = "brain"  # does not match "apple"


# ========== Word Bank Tests ==========

class TestWordBank:
    def test_word_list_has_500_plus_words(self):
        """Word bank should contain at least 500 words."""
        words = get_words()
        assert len(words) >= 500, f"Only {len(words)} words found"

    def test_all_words_are_5_letters(self):
        """All words should be exactly 5 letters."""
        words = get_words()
        non_5 = [w for w in words if len(w) != 5]
        assert len(non_5) == 0, f"Non-5-letter words: {non_5}"

    def test_all_words_are_lowercase(self):
        """All words should be lowercase."""
        words = get_words()
        for word in words:
            assert word == word.lower(), f"Word '{word}' is not lowercase"

    def test_all_words_are_alpha(self):
        """All words should contain only letters."""
        words = get_words()
        for word in words:
            assert word.isalpha(), f"Word '{word}' contains non-alpha characters"

    def test_no_duplicates(self):
        """Word list should have no duplicates."""
        words = get_words()
        assert len(words) == len(set(words)), "Word list contains duplicates"

    def test_is_valid_word_known_word(self):
        """is_valid_word should return True for known words."""
        assert is_valid_word("apple") is True

    def test_is_valid_word_unknown_word(self):
        """is_valid_word should return False for unknown words."""
        assert is_valid_word("xyzzy") is False

    def test_is_valid_word_case_insensitive(self):
        """is_valid_word should be case insensitive."""
        assert is_valid_word("APPLE") is True
        assert is_valid_word("Apple") is True


# ========== Feedback Logic Tests ==========

class TestGetFeedback:
    def test_all_green(self):
        """All letters correct and in position."""
        feedback = get_feedback("apple", "apple")
        for _, _, color in feedback:
            assert color == "green"

    def test_all_gray(self):
        """No letters match."""
        feedback = get_feedback("bbbbb", "apple")
        for _, _, color in feedback:
            assert color == "gray"

    def test_one_yellow(self):
        """One letter correct but wrong position."""
        feedback = get_feedback("xxxxa", "apple")
        # 'a' is in apple at position 0, we guessed at position 4
        assert feedback[4][2] == "yellow"

    def test_mixed_feedback(self):
        """Mixed green, yellow, gray feedback."""
        # crane = c r a n e
        # apple = a p p l e
        feedback = get_feedback("crane", "apple")
        # c(0) vs a(0) -> gray
        # r(1) vs p(1) -> gray
        # a(2) vs p(2) -> gray, but a is in apple at pos 0 -> yellow
        # n(3) vs l(3) -> gray
        # e(4) vs e(4) -> green
        assert feedback[0][2] == "gray"   # c
        assert feedback[1][2] == "gray"   # r
        assert feedback[2][2] == "yellow"  # a (in apple but wrong position)
        assert feedback[3][2] == "gray"   # n
        assert feedback[4][2] == "green"  # e

    def test_double_letter_one_green_one_gray(self):
        """Double letter in guess, only one in target."""
        feedback = get_feedback("booby", "brain")
        # b(0) vs b(0) -> green
        # o(1) vs r(1) -> gray
        # o(2) vs a(2) -> gray
        # b(3) vs i(3) -> gray (only one b in brain, already matched)
        # y(4) vs n(4) -> gray
        assert feedback[0][2] == "green"
        assert feedback[3][2] == "gray"

    def test_double_letter_both_present(self):
        """Double letter in guess, both in target but one wrong position."""
        # llama = l l a m a
        # label = l a b e l
        feedback = get_feedback("llama", "label")
        # l(0) vs l(0) -> green
        # l(1) -> yellow (label has l at pos 4, not matched yet)
        # a(2) -> yellow (label has a at pos 1)
        # m(3) -> gray
        # a(4) -> gray (label's a at pos 1 already matched by a(2))
        assert feedback[0][2] == "green"
        assert feedback[1][2] == "yellow"
        assert feedback[2][2] == "yellow"
        assert feedback[3][2] == "gray"
        assert feedback[4][2] == "gray"

    def test_feedback_length(self):
        """Feedback should have exactly WORD_LENGTH items."""
        feedback = get_feedback("hello", "world")
        assert len(feedback) == WORD_LENGTH

    def test_feedback_structure(self):
        """Each feedback item should be a tuple of (letter, color_code, color_name)."""
        feedback = get_feedback("hello", "world")
        for item in feedback:
            assert len(item) == 3
            letter, color_code, color_name = item
            assert isinstance(letter, str)
            assert isinstance(color_name, str)
            assert color_name in ("green", "yellow", "gray")

    def test_format_feedback_simple(self):
        """format_feedback_simple should return emoji string."""
        feedback = get_feedback("apple", "apple")
        result = format_feedback_simple(feedback)
        assert result == "🟩🟩🟩🟩🟩"

    def test_format_feedback_simple_mixed(self):
        """format_feedback_simple should handle mixed feedback."""
        feedback = get_feedback("crane", "apple")
        result = format_feedback_simple(feedback)
        assert len(result) == 5
        assert "🟩" in result or "🟨" in result or "⬜" in result


# ========== WordleGame Tests ==========

class TestWordleGame:
    def test_game_initialization_random(self):
        """Game should initialize with a random word."""
        game = WordleGame(mode="random")
        assert len(game.target_word) == WORD_LENGTH
        assert not game.game_over
        assert not game.won
        assert len(game.attempts) == 0

    def test_game_initialization_daily(self):
        """Daily mode should use date-based word."""
        game1 = WordleGame(mode="daily")
        game2 = WordleGame(mode="daily")
        assert game1.target_word == game2.target_word

    def test_game_initialization_with_target(self):
        """Game should accept a specific target word."""
        game = WordleGame(target_word="hello")
        assert game.target_word == "hello"

    def test_correct_guess_wins(self):
        """Guessing the target word should win the game."""
        game = WordleGame(target_word="apple")
        feedback = game.guess("apple")
        assert game.won is True
        assert game.game_over is True
        for _, _, color in feedback:
            assert color == "green"

    def test_wrong_guess_does_not_win(self):
        """Wrong guess should not win the game."""
        game = WordleGame(target_word="apple")
        game.guess(VALID_WORD_A)
        assert game.won is False
        assert game.game_over is False

    def test_game_over_after_max_attempts(self):
        """Game should end after max attempts."""
        game = WordleGame(target_word="apple")
        for _ in range(MAX_ATTEMPTS - 1):
            game.guess(VALID_WORD_A)
        assert game.game_over is False
        # Last attempt
        game.guess(VALID_WORD_A)
        assert game.game_over is True
        assert game.won is False

    def test_cannot_guess_after_game_over(self):
        """Guessing after game over should raise ValueError."""
        game = WordleGame(target_word="apple")
        for _ in range(MAX_ATTEMPTS):
            game.guess(VALID_WORD_A)
        with pytest.raises(ValueError):
            game.guess(VALID_WORD_B)

    def test_invalid_word_length(self):
        """Guessing wrong length should raise ValueError."""
        game = WordleGame(target_word="apple")
        with pytest.raises(ValueError):
            game.guess("hi")
        with pytest.raises(ValueError):
            game.guess("helloo")

    def test_invalid_word_not_in_bank(self):
        """Guessing a word not in the bank should raise ValueError."""
        game = WordleGame(target_word="apple")
        with pytest.raises(ValueError):
            game.guess("xyzzx")

    def test_non_alpha_input(self):
        """Guessing non-alpha input should raise ValueError."""
        game = WordleGame(target_word="apple")
        with pytest.raises(ValueError):
            game.guess("12345")

    def test_remaining_attempts(self):
        """Remaining attempts should decrease after each guess."""
        game = WordleGame(target_word="apple")
        assert game.get_remaining_attempts() == MAX_ATTEMPTS
        game.guess(VALID_WORD_A)
        assert game.get_remaining_attempts() == MAX_ATTEMPTS - 1

    def test_get_result_summary_before_game_over(self):
        """get_result_summary should return None before game over."""
        game = WordleGame(target_word="apple")
        assert game.get_result_summary() is None

    def test_get_result_summary_after_win(self):
        """get_result_summary should return correct data after win."""
        game = WordleGame(target_word="apple")
        game.guess("apple")
        summary = game.get_result_summary()
        assert summary["won"] is True
        assert summary["attempts"] == 1
        assert summary["target_word"] == "apple"

    def test_get_result_summary_after_loss(self):
        """get_result_summary should return correct data after loss."""
        game = WordleGame(target_word="apple")
        for _ in range(MAX_ATTEMPTS):
            game.guess(VALID_WORD_A)
        summary = game.get_result_summary()
        assert summary["won"] is False
        assert summary["attempts"] == MAX_ATTEMPTS
        assert summary["target_word"] == "apple"

    def test_get_daily_word_consistency(self):
        """get_daily_word should return same word for same date."""
        word_list = get_words()
        word1 = get_daily_word(word_list)
        word2 = get_daily_word(word_list)
        assert word1 == word2

    def test_get_random_word_variety(self):
        """get_random_word should return different words sometimes."""
        word_list = get_words()
        words = {get_random_word(word_list) for _ in range(20)}
        assert len(words) > 1

    def test_case_insensitive_guess(self):
        """Guesses should be case insensitive."""
        game = WordleGame(target_word="apple")
        feedback = game.guess("APPLE")
        assert game.won is True
        for _, _, color in feedback:
            assert color == "green"


# ========== Storage Tests ==========

class TestStorage:
    @pytest.fixture(autouse=True)
    def setup_method(self):
        """Use a temporary scores file for each test."""
        self.temp_dir = tempfile.mkdtemp()
        self.patcher = patch("storage.SCORES_FILE",
                             os.path.join(self.temp_dir, "scores.json"))
        self.mock_scores_file = self.patcher.start()
        yield
        self.patcher.stop()
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def test_load_scores_default(self):
        """Loading scores when no file exists should return defaults."""
        scores = load_scores()
        assert scores["total_games"] == 0
        assert scores["wins"] == 0
        assert scores["current_streak"] == 0
        assert scores["max_streak"] == 0

    def test_record_win(self):
        """Recording a win should update scores correctly."""
        scores = record_game(won=True, attempts=3, mode="random")
        assert scores["total_games"] == 1
        assert scores["wins"] == 1
        assert scores["current_streak"] == 1
        assert scores["max_streak"] == 1
        assert scores["guess_distribution"][3] == 1

    def test_record_loss(self):
        """Recording a loss should update scores correctly."""
        scores = record_game(won=False, attempts=6, mode="daily")
        assert scores["total_games"] == 1
        assert scores["wins"] == 0
        assert scores["current_streak"] == 0

    def test_streak_tracking(self):
        """Streak should increment on consecutive wins."""
        record_game(won=True, attempts=2, mode="random")
        record_game(won=True, attempts=3, mode="random")
        scores = record_game(won=True, attempts=4, mode="random")
        assert scores["current_streak"] == 3
        assert scores["max_streak"] == 3

    def test_streak_reset_on_loss(self):
        """Streak should reset after a loss."""
        record_game(won=True, attempts=2, mode="random")
        record_game(won=True, attempts=3, mode="random")
        scores = record_game(won=False, attempts=6, mode="random")
        assert scores["current_streak"] == 0
        assert scores["max_streak"] == 2

    def test_get_stats(self):
        """get_stats should return formatted statistics."""
        record_game(won=True, attempts=3, mode="random")
        record_game(won=False, attempts=6, mode="daily")
        stats = get_stats()
        assert stats["total_games"] == 2
        assert stats["wins"] == 1
        assert stats["losses"] == 1
        assert stats["win_rate"] == 50.0
        assert stats["current_streak"] == 0
        assert stats["max_streak"] == 1

    def test_get_stats_empty(self):
        """get_stats with no games should return zeros."""
        stats = get_stats()
        assert stats["total_games"] == 0
        assert stats["win_rate"] == 0.0

    def test_history_limited_to_100(self):
        """History should be limited to 100 entries."""
        for i in range(105):
            record_game(won=True, attempts=3, mode="random")
        scores = load_scores()
        assert len(scores["history"]) == 100


# ========== Integration Tests ==========

class TestIntegration:
    def test_full_game_win(self):
        """Simulate a full winning game."""
        game = WordleGame(target_word="apple")
        assert not game.game_over

        # Wrong guess
        game.guess(VALID_WORD_A)
        assert not game.game_over
        assert not game.won
        assert len(game.attempts) == 1

        # Correct guess
        game.guess("apple")
        assert game.game_over
        assert game.won
        assert len(game.attempts) == 2

        summary = game.get_result_summary()
        assert summary["won"] is True
        assert summary["attempts"] == 2

    def test_full_game_loss(self):
        """Simulate a full losing game."""
        game = WordleGame(target_word="apple")

        for i in range(MAX_ATTEMPTS):
            assert not game.game_over
            game.guess(VALID_WORD_A)

        assert game.game_over
        assert not game.won

        summary = game.get_result_summary()
        assert summary["won"] is False

    def test_feedback_correctness(self):
        """Verify feedback for a known scenario."""
        # Target: "brain", Guess: "crane"
        # c(0) vs b(0) -> gray
        # r(1) vs r(1) -> green
        # a(2) vs a(2) -> green
        # n(3) vs i(3) -> yellow (n is in brain at pos 4)
        # e(4) vs n(4) -> gray
        feedback = get_feedback("crane", "brain")
        assert feedback[0][2] == "gray"   # c
        assert feedback[1][2] == "green"  # r
        assert feedback[2][2] == "green"  # a
        assert feedback[3][2] == "yellow" # n
        assert feedback[4][2] == "gray"   # e

    def test_daily_mode_different_days(self):
        """Daily mode should work correctly."""
        word_list = get_words()
        word = get_daily_word(word_list)
        assert len(word) == WORD_LENGTH
        assert word in word_list
