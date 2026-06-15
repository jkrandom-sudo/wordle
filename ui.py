"""UI module for Wordle - ANSI colors, menus, and display functions."""

import os
import sys
import json

from wordle_game import format_feedback, MAX_ATTEMPTS, WORD_LENGTH

# ANSI color codes
RESET = "\033[0m"
BOLD = "\033[1m"
DIM = "\033[2m"

# Text colors
TEXT_BLACK = "\033[30m"
TEXT_RED = "\033[31m"
TEXT_GREEN = "\033[32m"
TEXT_YELLOW = "\033[33m"
TEXT_BLUE = "\033[34m"
TEXT_MAGENTA = "\033[35m"
TEXT_CYAN = "\033[36m"
TEXT_WHITE = "\033[37m"

# Background colors
BG_GREEN = "\033[48;5;28m"
BG_YELLOW = "\033[48;5;220m"
BG_GRAY = "\033[48;5;240m"
BG_DARK = "\033[48;5;236m"
BG_BLUE = "\033[48;5;27m"

# Key display colors
KEY_CORRECT = "\033[48;5;28m\033[97m"
KEY_PRESENT = "\033[48;5;220m\033[97m"
KEY_ABSENT = "\033[48;5;240m\033[97m"
KEY_UNUSED = "\033[48;5;235m\033[97m"

CONFIG_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "config.json")


def load_config():
    """Load configuration from config.json."""
    try:
        with open(CONFIG_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return {"language": "zh", "sound": True, "volume": 70}


def save_config(config):
    """Save configuration to config.json."""
    with open(CONFIG_FILE, "w", encoding="utf-8") as f:
        json.dump(config, f, indent=4, ensure_ascii=False)


def clear_screen():
    """Clear the terminal screen."""
    os.system("cls" if os.name == "nt" else "clear")


def print_banner():
    """Print the game banner."""
    banner = f"""
{BOLD}{TEXT_GREEN}╔══════════════════════════════════╗
║          WORDLE  猜词游戏         ║
╚══════════════════════════════════╝{RESET}
"""
    print(banner)


def print_menu():
    """Print the main menu."""
    print(f"\n{BOLD}{TEXT_CYAN}=== 主菜单 ==={RESET}\n")
    print(f"  {TEXT_GREEN}1{RESET}. 新游戏 - 随机模式")
    print(f"  {TEXT_GREEN}2{RESET}. 新游戏 - 每日模式")
    print(f"  {TEXT_GREEN}3{RESET}. 游戏记录")
    print(f"  {TEXT_GREEN}4{RESET}. 设置")
    print(f"  {TEXT_GREEN}5{RESET}. 帮助")
    print(f"  {TEXT_GREEN}0{RESET}. 退出\n")


def print_help():
    """Print help information."""
    clear_screen()
    print_banner()
    print(f"\n{BOLD}{TEXT_CYAN}=== 帮助 ==={RESET}\n")
    print(f"  Wordle 是一款猜词游戏。你需要猜出一个5个字母的单词。")
    print(f"  每次猜测后，字母会以不同颜色显示提示：\n")
    print(f"  {BG_GREEN}   {RESET} {TEXT_GREEN}绿色{RESET} - 字母正确且在正确位置")
    print(f"  {BG_YELLOW}   {RESET} {TEXT_YELLOW}黄色{RESET} - 字母正确但位置不对")
    print(f"  {BG_GRAY}   {RESET} {TEXT_GRAY}灰色{RESET} - 字母不在单词中\n")
    print(f"  {BOLD}游戏模式：{RESET}")
    print(f"  • 随机模式 - 每次随机选词")
    print(f"  • 每日模式 - 每天同一单词，可与朋友比拼\n")
    print(f"  你共有 {MAX_ATTEMPTS} 次猜测机会。祝你好运！\n")
    input(f"{DIM}按 Enter 键返回主菜单...{RESET}")


def print_keyboard(keyboard_state):
    """Print the keyboard with color-coded keys."""
    rows = ["qwertyuiop", "asdfghjkl", "zxcvbnm"]
    print(f"\n{DIM}键盘状态：{RESET}")
    for row in rows:
        line = "  "
        for ch in row:
            state = keyboard_state.get(ch, "unused")
            if state == "correct":
                line += f"{KEY_CORRECT} {ch.upper()} {RESET}"
            elif state == "present":
                line += f"{KEY_PRESENT} {ch.upper()} {RESET}"
            elif state == "absent":
                line += f"{KEY_ABSENT} {ch.upper()} {RESET}"
            else:
                line += f"{KEY_UNUSED} {ch.upper()} {RESET}"
        print(line)
    print()


def update_keyboard_state(keyboard_state, feedback):
    """Update keyboard state based on feedback."""
    for letter, _, color in feedback:
        if color == "green":
            keyboard_state[letter] = "correct"
        elif color == "yellow":
            # Only upgrade from absent/unused to present
            if keyboard_state.get(letter) not in ("correct",):
                keyboard_state[letter] = "present"
        elif color == "gray":
            # Only set to absent if not already correct or present
            if keyboard_state.get(letter) not in ("correct", "present"):
                keyboard_state[letter] = "absent"


def print_game_board(game):
    """Print the current game board."""
    print(f"\n{BOLD}第 {len(game.attempts) + 1}/{MAX_ATTEMPTS} 次猜测{RESET}\n")

    # Print previous guesses with feedback
    for i, feedback in enumerate(game.feedbacks):
        print(f"  {format_feedback(feedback)}")
        print()

    # Print empty rows for remaining attempts
    remaining = MAX_ATTEMPTS - len(game.attempts)
    for _ in range(remaining):
        empty = f"{DIM}"
        for _ in range(WORD_LENGTH):
            empty += " _ "
        empty += f"{RESET}"
        print(f"  {empty}")
        print()


def print_result(game):
    """Print the game result."""
    summary = game.get_result_summary()
    if not summary:
        return

    clear_screen()
    print_banner()

    if summary["won"]:
        print(f"\n{TEXT_GREEN}{BOLD}🎉 恭喜你猜对了！ 🎉{RESET}\n")
        print(f"  单词: {TEXT_GREEN}{summary['target_word'].upper()}{RESET}")
        print(f"  用了 {summary['attempts']} 次猜测\n")
    else:
        print(f"\n{TEXT_RED}{BOLD}😢 很遗憾，没猜出来 😢{RESET}\n")
        print(f"  正确答案: {TEXT_GREEN}{summary['target_word'].upper()}{RESET}\n")

    # Print all guesses
    print(f"  {BOLD}你的猜测：{RESET}\n")
    for feedback in game.feedbacks:
        print(f"  {format_feedback(feedback)}")
        print()

    print()


def print_stats(stats):
    """Print game statistics."""
    clear_screen()
    print_banner()
    print(f"\n{BOLD}{TEXT_CYAN}=== 游戏记录 ==={RESET}\n")

    total = stats["total_games"]
    if total == 0:
        print(f"  {DIM}还没有游戏记录，快去玩一局吧！{RESET}\n")
        input(f"{DIM}按 Enter 键返回主菜单...{RESET}")
        return

    wins = stats["wins"]
    losses = stats["losses"]
    win_rate = stats["win_rate"]

    print(f"  {TEXT_WHITE}总场次:{RESET}       {total}")
    print(f"  {TEXT_GREEN}胜利:{RESET}          {wins}")
    print(f"  {TEXT_RED}失败:{RESET}          {losses}")
    print(f"  {TEXT_YELLOW}胜率:{RESET}          {win_rate:.1f}%")
    print(f"  {TEXT_GREEN}当前连胜:{RESET}      {stats['current_streak']}")
    print(f"  {TEXT_GREEN}最长连胜:{RESET}      {stats['max_streak']}")

    # Guess distribution bar chart
    print(f"\n  {BOLD}猜测分布：{RESET}\n")
    dist = stats["guess_distribution"]
    max_count = max(dist.values()) if dist else 1
    for i in range(1, 7):
        count = dist.get(i, 0)
        bar_len = int((count / max_count) * 20) if max_count > 0 else 0
        bar = "█" * bar_len
        print(f"    {i}: {bar} {count}")

    print()
    input(f"{DIM}按 Enter 键返回主菜单...{RESET}")


def print_settings(config):
    """Print and handle settings menu."""
    while True:
        clear_screen()
        print_banner()
        print(f"\n{BOLD}{TEXT_CYAN}=== 设置 ==={RESET}\n")

        lang_text = "中文" if config["language"] == "zh" else "English"
        sound_text = "开" if config["sound"] else "关"

        print(f"  {TEXT_GREEN}1{RESET}. 语言: {lang_text}")
        print(f"  {TEXT_GREEN}2{RESET}. 音效: {sound_text}")
        print(f"  {TEXT_GREEN}3{RESET}. 音量: {config['volume']}%")
        print(f"  {TEXT_GREEN}0{RESET}. 返回主菜单\n")

        choice = input("请选择: ").strip()

        if choice == "1":
            if config["language"] == "zh":
                config["language"] = "en"
            else:
                config["language"] = "zh"
            save_config(config)
        elif choice == "2":
            config["sound"] = not config["sound"]
            save_config(config)
        elif choice == "3":
            try:
                vol = input("请输入音量 (0-100): ").strip()
                vol = int(vol)
                config["volume"] = max(0, min(100, vol))
                save_config(config)
            except ValueError:
                pass
        elif choice == "0":
            break


def print_game_over_menu():
    """Print the game over menu and return user choice."""
    print(f"\n  {TEXT_GREEN}1{RESET}. 再来一局")
    print(f"  {TEXT_GREEN}2{RESET}. 返回主菜单\n")
    return input("请选择: ").strip()
