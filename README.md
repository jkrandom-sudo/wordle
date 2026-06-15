# Wordle 猜词游戏

一个支持中英文双语的命令行 Wordle 猜词游戏，纯 Python 实现，无需外部依赖。

A bilingual (Chinese/English) Wordle word-guessing game for the command line, written in pure Python with no external dependencies.

## 游戏截图 / Screenshot

```
╔══════════════════════════════════╗
║          WORDLE  猜词游戏         ║
╚══════════════════════════════════╝

=== 主菜单 ===
  1. 新游戏 - 随机模式
  2. 新游戏 - 每日模式
  3. 游戏记录
  4. 设置
  5. 帮助
  0. 退出
```

## 功能特点 / Features

- 🎮 **经典 Wordle 玩法** — 猜 5 字母单词，6 次机会，彩色反馈
- 🌏 **双语支持** — 一键切换中文/英文界面
- 📅 **每日挑战** — 每日一个固定单词（基于日期种子）
- 🎲 **随机模式** — 每次随机抽取单词
- 📊 **计分系统** — 胜场、连胜、猜词分布、胜率统计
- 👤 **多人档案** — 支持多个玩家独立记录
- ⚙️ **可设置** — 语言、音效、音量、速度均可调节
- 🔊 **音效反馈** — 终端蜂鸣提示操作反馈
- ✅ **完整测试** — 47 个自动化测试覆盖所有核心功能

- 🎮 **Classic Wordle** — Guess 5-letter words, 6 attempts, color-coded feedback
- 🌏 **Bilingual UI** — Toggle between Chinese and English at any time
- 📅 **Daily Challenge** — Fixed word each day (date-seeded)
- 🎲 **Random Mode** — Random word every game
- 📊 **Score System** — Wins, streaks, guess distribution, win rate
- 👤 **Multiple Profiles** — Track scores for different players
- ⚙️ **Settings** — Language, sound, volume, animation speed
- 🔊 **Sound Effects** — Terminal beeps for game feedback
- ✅ **47 Tests** — Comprehensive automated test coverage

## 快速开始 / Quick Start

### 环境要求 / Requirements

- Python 3.8+
- 无需第三方依赖（纯标准库）
- No third-party dependencies (stdlib only)

### 运行游戏 / Run the Game

```bash
cd ~/games/wordle
python3 game.py
```

### 运行测试 / Run Tests

```bash
cd ~/games/wordle
python3 -m pytest test_wordle.py -v
```

## 游戏规则 / How to Play

1. 猜一个 5 字母的英文单词
2. 每次猜测后，字母会按颜色反馈：
   - 🟩 **绿色** — 字母正确且位置正确
   - 🟨 **黄色** — 字母正确但位置错误
   - ⬜ **灰色** — 字母不在单词中
3. 6 次机会内猜中即获胜

1. Guess a 5-letter English word
2. After each guess, letters show color feedback:
   - 🟩 **Green** — Correct letter, correct position
   - 🟨 **Yellow** — Correct letter, wrong position
   - ⬜ **Gray** — Letter not in word
3. Win if you guess correctly within 6 attempts

## 项目结构 / Project Structure

```
game.py          — 主入口，游戏循环和菜单
wordle_game.py   — 游戏逻辑（单词选择、反馈计算、状态管理）
ui.py            — 显示界面（ANSI 彩色输出、格式、键盘布局）
storage.py       — 数据持久化（分数、配置、历史记录 JSON 存储）
words.py         — 单词库（500+ 常用 5 字母英文单词）
test_wordle.py   — 自动化测试（47 个测试用例）
config.json      — 用户配置文件（运行时生成）
scores.json      — 分数记录文件（运行时生成）
```

## 操作指南 / Controls

| 按键 | 功能 |
|------|------|
| A-Z  | 输入字母 |
| Backspace | 删除字母 |
| Enter | 提交猜测 |
| 0-5  | 菜单选择 |
| Ctrl+C | 退出游戏 |

## 技术栈 / Tech Stack

- **语言**: Python 3
- **依赖**: 纯标准库（pure stdlib）
- **测试**: pytest
- **界面**: ANSI 转义码彩色终端输出
- **数据**: JSON 文件持久化

## GitHub

https://github.com/jkrandom-sudo/wordle

## License

MIT
