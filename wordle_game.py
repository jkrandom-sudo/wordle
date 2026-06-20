"""Wordle game logic - feedback calculation, word selection, and game state."""

import random
import hashlib
from datetime import date
from words import get_words, is_valid_word


# ANSI color codes
GREEN = "\033[48;5;28m\033[97m"      # Correct position
YELLOW = "\033[48;5;220m\033[97m"    # Wrong position
GRAY = "\033[48;5;240m\033[97m"      # Not in word
RESET = "\033[0m"

MAX_ATTEMPTS = 6
WORD_LENGTH = 5


def get_daily_word(word_list):
    """Get the word of the day based on current date."""
    today = date.today().isoformat()
    hash_val = hashlib.md5(today.encode()).hexdigest()
    index = int(hash_val, 16) % len(word_list)
    return word_list[index]


def get_random_word(word_list):
    """Get a random word from the list."""
    return random.choice(word_list)


def get_feedback(guess, target):
    """
    Calculate color feedback for a guess.
    Returns a list of tuples: (letter, color_code, color_name).
    color_name is one of: 'green', 'yellow', 'gray'
    """
    guess = guess.lower()
    target = target.lower()

    result = []
    target_letters = list(target)
    # Track which target letters have been matched
    matched = [False] * WORD_LENGTH

    # First pass: mark greens (exact matches)
    for i in range(WORD_LENGTH):
        if guess[i] == target[i]:
            result.append((guess[i], GREEN, "green"))
            matched[i] = True
        else:
            result.append((guess[i], None, None))  # placeholder

    # Second pass: mark yellows and grays
    for i in range(WORD_LENGTH):
        if result[i][2] == "green":
            continue

        # Check if the letter exists in remaining target letters
        found = False
        for j in range(WORD_LENGTH):
            if not matched[j] and guess[i] == target[j]:
                found = True
                matched[j] = True
                break

        if found:
            result[i] = (guess[i], YELLOW, "yellow")
        else:
            result[i] = (guess[i], GRAY, "gray")

    return result


def format_feedback(feedback):
    """Format feedback as a colored string for display."""
    parts = []
    for letter, color, _ in feedback:
        parts.append(f"{color} {letter.upper()} {RESET}")
    return " ".join(parts)


def format_feedback_simple(feedback):
    """Format feedback as a simple string of emoji/letters (for tests)."""
    result = ""
    for _, _, color in feedback:
        if color == "green":
            result += "🟩"
        elif color == "yellow":
            result += "🟨"
        else:
            result += "⬜"
    return result


class WordleGame:
    """Represents a single game of Wordle."""

    def __init__(self, word_list=None, mode="random", target_word=None):
        """
        Initialize a new game.
        mode: 'daily' or 'random'
        """
        self.word_list = word_list or get_words()
        self.mode = mode
        self.max_attempts = MAX_ATTEMPTS
        self.word_length = WORD_LENGTH

        if target_word:
            self.target_word = target_word.lower()
        elif mode == "daily":
            self.target_word = get_daily_word(self.word_list)
        else:
            self.target_word = get_random_word(self.word_list)

        self.attempts = []
        self.feedbacks = []
        self.game_over = False
        self.won = False

    def guess(self, word):
        """
        Make a guess. Returns feedback list.
        Raises ValueError if word is invalid or game is over.
        """
        word = word.lower()

        if self.game_over:
            raise ValueError("游戏已结束，无法继续猜测")

        if not word or not word.strip():
            raise ValueError("请输入一个5个字母的单词")

        if len(word) != self.word_length:
            raise ValueError(f"单词长度必须为{self.word_length}个字母")

        if not word.isalpha():
            raise ValueError("只能输入字母")

        if not is_valid_word(word):
            raise ValueError(f"'{word}' 不在单词库中")

        feedback = get_feedback(word, self.target_word)
        self.attempts.append(word)
        self.feedbacks.append(feedback)

        if word == self.target_word:
            self.won = True
            self.game_over = True
        elif len(self.attempts) >= self.max_attempts:
            self.game_over = True

        return feedback

    def get_remaining_attempts(self):
        """Get the number of remaining attempts."""
        return self.max_attempts - len(self.attempts)

    def get_result_summary(self):
        """Get a summary of the game result."""
        if not self.game_over:
            return None

        if self.won:
            return {
                "won": True,
                "attempts": len(self.attempts),
                "target_word": self.target_word,
                "mode": self.mode,
            }
        else:
            return {
                "won": False,
                "attempts": self.max_attempts,
                "target_word": self.target_word,
                "mode": self.mode,
            }
