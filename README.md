# 🍅 Pomodoro Timer

A beautiful, feature-rich Pomodoro timer that runs in your terminal with stunning animations and comprehensive productivity tracking.

## ✨ Features

- ⏱️ **Animated Countdown** - Large ASCII art display with smooth animations
- 🎨 **Color-Coded Sessions** - Red for work, green for short breaks, blue for long breaks
- 📊 **Live Progress Bar** - Visual representation of session progress
- ⌨️ **Interactive Controls** - Easy keyboard shortcuts for all actions
- 💾 **Persistent Tracking** - All sessions saved to `~/.pomo_history.json`
- 📈 **Detailed Statistics** - View today, this week, and all-time stats
- 🔥 **Streak Tracking** - Track consecutive days and your best streak
- 🔔 **Notifications** - Audio and visual alerts when sessions complete
- ⏸️ **Pause/Resume** - Full control over your sessions

## 📦 Installation

1. **Clone or download this repository**

2. **Create a virtual environment (recommended):**
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Make the scripts executable (optional):**
   ```bash
   chmod +x pomo.py run.sh
   ```

## 🚀 Usage

**Option 1: Using the launcher script (easiest)**
```bash
./run.sh
```

**Option 2: Manual activation**
```bash
source venv/bin/activate  # Activate virtual environment
python pomo.py
```

**Option 3: Direct execution (if made executable)**
```bash
./pomo.py
```

## ⌨️ Keyboard Shortcuts

| Key | Action |
|-----|--------|
| `SPACE` | Start / Pause / Resume timer |
| `R` | Reset current session |
| `S` | Skip to next session |
| `V` | View productivity statistics |
| `C` | Open settings (adjust timer durations) |
| `ESC` | Return to timer from stats/settings view |
| `Q` | Quit application |

## ⚙️ Customization

### Interactive Settings (Recommended)

Press `C` while the timer is running to open the interactive settings screen where you can:
- Adjust work session duration (1-120 minutes)
- Adjust short break duration (1-60 minutes)  
- Adjust long break duration (1-60 minutes)
- Change how many pomodoros before a long break (1-10)

**Controls in Settings:**
- `W/S` - Navigate up/down
- `A/D` - Decrease/Increase values
- `ENTER` - Save changes
- `ESC` - Cancel

Settings are automatically saved to `~/.pomo_config.json` and persist across sessions.

### Manual Configuration

Alternatively, you can edit the config file directly:
```bash
nano ~/.pomo_config.json
```

Or edit the default constants in `pomo.py`:
```python
DEFAULT_WORK_DURATION = 25  # minutes
DEFAULT_SHORT_BREAK_DURATION = 5  # minutes
DEFAULT_LONG_BREAK_DURATION = 15  # minutes
DEFAULT_POMODOROS_UNTIL_LONG_BREAK = 4
```

## 📊 Statistics Tracking

The timer automatically tracks:
- ✅ Completed sessions per day
- ⏱️ Total productive time
- 🔥 Current and best streaks
- 📈 Average sessions per day
- 📅 Complete session history

All data is stored in `~/.pomo_history.json` and persists across sessions.

## 🎯 The Pomodoro Technique

1. Choose a task
2. Work for 25 minutes (1 pomodoro)
3. Take a 5-minute break
4. After 4 pomodoros, take a 15-minute break
5. Repeat!

## 🛠️ Customization

To customize session durations, edit the constants at the top of `pomo.py`:

```python
WORK_DURATION = 25 * 60  # 25 minutes
SHORT_BREAK_DURATION = 5 * 60  # 5 minutes
LONG_BREAK_DURATION = 15 * 60  # 15 minutes
POMODOROS_UNTIL_LONG_BREAK = 4
```

## 📝 Requirements

- Python 3.7+
- rich >= 13.0.0
- pyfiglet >= 0.8.0

## 🐛 Troubleshooting

**Timer not responding to keyboard input?**
- Make sure you're running the timer in an interactive terminal (not in background)
- The timer uses standard input, so it won't work if stdin is redirected

**Colors not displaying correctly?**
- Ensure your terminal supports 256 colors
- Try a modern terminal like iTerm2, Windows Terminal, or GNOME Terminal

**Timer seems to freeze?**
- Press Ctrl+C to quit and restart
- Check that your terminal window has focus

## 📄 License

MIT License - Feel free to use and modify as you wish!

## 🙏 Acknowledgments

Built with:
- [Rich](https://github.com/Textualize/rich) - Beautiful terminal formatting
- [PyFiglet](https://github.com/pwaller/pyfiglet) - ASCII art text

---

**Stay productive! 🍅**
