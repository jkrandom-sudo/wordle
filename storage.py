"""Storage module for Wordle - score tracking with JSON file."""

import json
import os
from datetime import datetime


SCORES_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "scores.json")


def _get_default_scores():
    """Return the default scores structure."""
    return {
        "total_games": 0,
        "wins": 0,
        "current_streak": 0,
        "max_streak": 0,
        "guess_distribution": {1: 0, 2: 0, 3: 0, 4: 0, 5: 0, 6: 0},
        "last_played": None,
        "history": [],
    }


def load_scores():
    """Load scores from the JSON file."""
    if not os.path.exists(SCORES_FILE):
        return _get_default_scores()
    try:
        with open(SCORES_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, IOError):
        return _get_default_scores()


def save_scores(scores):
    """Save scores to the JSON file."""
    with open(SCORES_FILE, "w", encoding="utf-8") as f:
        json.dump(scores, f, indent=2, ensure_ascii=False)


def record_game(won, attempts, mode):
    """
    Record a game result and return the updated scores.
    """
    scores = load_scores()
    scores["total_games"] += 1
    scores["last_played"] = datetime.now().isoformat()

    if won:
        scores["wins"] += 1
        scores["current_streak"] += 1
        if scores["current_streak"] > scores["max_streak"]:
            scores["max_streak"] = scores["current_streak"]
        # Record guess distribution (clamp to 1-6)
        dist_key = min(max(attempts, 1), 6)
        scores["guess_distribution"][dist_key] = scores["guess_distribution"].get(dist_key, 0) + 1
    else:
        scores["current_streak"] = 0

    # Add to history (keep last 100 games)
    scores["history"].append({
        "won": won,
        "attempts": attempts,
        "mode": mode,
        "date": datetime.now().isoformat(),
    })
    if len(scores["history"]) > 100:
        scores["history"] = scores["history"][-100:]

    save_scores(scores)
    return scores


def get_stats():
    """Get formatted statistics from scores."""
    scores = load_scores()
    total = scores["total_games"]
    wins = scores["wins"]

    win_rate = (wins / total * 100) if total > 0 else 0

    stats = {
        "total_games": total,
        "wins": wins,
        "losses": total - wins,
        "win_rate": win_rate,
        "current_streak": scores["current_streak"],
        "max_streak": scores["max_streak"],
        "guess_distribution": scores["guess_distribution"],
    }
    return stats
