#!/usr/bin/env python3
"""Wordle - 猜词游戏主程序"""

import sys

from words import get_words
from wordle_game import WordleGame, WORD_LENGTH
from ui import (
    clear_screen, print_banner, print_menu, print_help,
    print_game_board, print_result, print_stats, print_settings,
    print_game_over_menu, print_keyboard, update_keyboard_state,
    load_config, TEXT_GREEN, TEXT_RED, TEXT_CYAN, RESET, DIM,
)
from storage import record_game, get_stats


def play_game(mode="random"):
    """Run a single game session."""
    word_list = get_words()
    game = WordleGame(word_list=word_list, mode=mode)
    keyboard_state = {}

    while not game.game_over:
        clear_screen()
        print_banner()

        if mode == "daily":
            print(f"{TEXT_CYAN}📅 每日模式{RESET}")
        else:
            print(f"{TEXT_CYAN}🎲 随机模式{RESET}")

        print_game_board(game)
        print_keyboard(keyboard_state)

        guess = input(f"请输入一个{WORD_LENGTH}个字母的单词: ").strip().lower()

        if guess == "quit" or guess == "exit":
            return

        try:
            feedback = game.guess(guess)
            update_keyboard_state(keyboard_state, feedback)
        except ValueError as e:
            print(f"\n{TEXT_RED}⚠ {e}{RESET}")
            input(f"{DIM}按 Enter 键继续...{RESET}")
            continue

    # Game over
    clear_screen()
    print_banner()
    print_result(game)

    # Record score
    summary = game.get_result_summary()
    if summary:
        record_game(summary["won"], summary["attempts"], summary["mode"])

    # Game over menu
    choice = print_game_over_menu()
    if choice == "1":
        play_game(mode)
    # else: return to main menu


def main():
    """Main entry point."""
    config = load_config()

    while True:
        clear_screen()
        print_banner()
        print_menu()

        choice = input("请选择: ").strip()

        if choice == "1":
            play_game("random")
        elif choice == "2":
            play_game("daily")
        elif choice == "3":
            stats = get_stats()
            print_stats(stats)
        elif choice == "4":
            config = load_config()
            print_settings(config)
        elif choice == "5":
            print_help()
        elif choice == "0":
            clear_screen()
            print(f"\n{TEXT_GREEN}感谢游玩，再见！{RESET}\n")
            sys.exit(0)
        else:
            print(f"\n{TEXT_RED}无效选择，请重试{RESET}")
            input(f"{DIM}按 Enter 键继续...{RESET}")


if __name__ == "__main__":
    main()
