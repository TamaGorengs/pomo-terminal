#!/usr/bin/env python3
"""
Pomodoro Timer - A beautiful terminal-based Pomodoro timer with animations and statistics
"""

import json
import os
import sys
import time
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Optional

from pyfiglet import figlet_format
from rich.console import Console
from rich.layout import Layout
from rich.live import Live
from rich.panel import Panel
from rich.progress import BarColumn, Progress, TextColumn
from rich.table import Table
from rich.text import Text
from rich.align import Align

# Constants
WORK_DURATION = 25 * 60  # 25 minutes
SHORT_BREAK_DURATION = 5 * 60  # 5 minutes
LONG_BREAK_DURATION = 15 * 60  # 15 minutes
POMODOROS_UNTIL_LONG_BREAK = 4

HISTORY_FILE = Path.home() / ".pomo_history.json"


class SessionType:
    """Session type constants"""
    WORK = "work"
    SHORT_BREAK = "short_break"
    LONG_BREAK = "long_break"


class PomodoroTimer:
    """Main Pomodoro Timer class"""

    def __init__(self):
        self.console = Console()
        self.session_type = SessionType.WORK
        self.time_remaining = WORK_DURATION
        self.is_running = False
        self.is_paused = False
        self.completed_pomodoros = 0
        self.start_time = None
        self.pause_time = None
        self.history = self.load_history()
        self.current_session_start = None
        self.view_mode = "timer"  # "timer" or "stats"

    def load_history(self) -> Dict:
        """Load session history from file"""
        if HISTORY_FILE.exists():
            try:
                with open(HISTORY_FILE, 'r') as f:
                    return json.load(f)
            except (json.JSONDecodeError, IOError):
                return self.create_empty_history()
        return self.create_empty_history()

    def create_empty_history(self) -> Dict:
        """Create empty history structure"""
        return {
            "sessions": [],
            "stats": {
                "total_sessions": 0,
                "total_time": 0,
                "current_streak": 0,
                "best_streak": 0,
                "last_session_date": None
            }
        }

    def save_history(self):
        """Save session history to file"""
        try:
            with open(HISTORY_FILE, 'w') as f:
                json.dump(self.history, f, indent=2)
        except IOError as e:
            self.console.print(f"[red]Error saving history: {e}[/red]")

    def record_session(self, session_type: str, duration: int, completed: bool = True):
        """Record a completed session"""
        now = datetime.now()
        session = {
            "date": now.strftime("%Y-%m-%d"),
            "timestamp": now.isoformat(),
            "type": session_type,
            "duration": duration,
            "completed": completed
        }
        self.history["sessions"].append(session)

        if completed and session_type == SessionType.WORK:
            self.history["stats"]["total_sessions"] += 1
            self.history["stats"]["total_time"] += duration
            self.update_streak()

        self.save_history()

    def update_streak(self):
        """Update streak information"""
        today = datetime.now().strftime("%Y-%m-%d")
        last_date = self.history["stats"].get("last_session_date")

        if last_date:
            last_dt = datetime.strptime(last_date, "%Y-%m-%d")
            today_dt = datetime.strptime(today, "%Y-%m-%d")
            days_diff = (today_dt - last_dt).days

            if days_diff == 0:
                # Same day, streak continues
                pass
            elif days_diff == 1:
                # Consecutive day
                self.history["stats"]["current_streak"] += 1
            else:
                # Streak broken
                self.history["stats"]["current_streak"] = 1
        else:
            # First session
            self.history["stats"]["current_streak"] = 1

        # Update best streak
        current = self.history["stats"]["current_streak"]
        best = self.history["stats"].get("best_streak", 0)
        if current > best:
            self.history["stats"]["best_streak"] = current

        self.history["stats"]["last_session_date"] = today

    def get_today_stats(self) -> Dict:
        """Get statistics for today"""
        today = datetime.now().strftime("%Y-%m-%d")
        today_sessions = [s for s in self.history["sessions"] if s["date"] == today and s["type"] == SessionType.WORK and s["completed"]]
        
        return {
            "sessions": len(today_sessions),
            "time": sum(s["duration"] for s in today_sessions)
        }

    def get_week_stats(self) -> Dict:
        """Get statistics for this week"""
        today = datetime.now()
        week_start = today - timedelta(days=today.weekday())
        week_sessions = [
            s for s in self.history["sessions"]
            if datetime.fromisoformat(s["timestamp"]) >= week_start
            and s["type"] == SessionType.WORK
            and s["completed"]
        ]
        
        return {
            "sessions": len(week_sessions),
            "time": sum(s["duration"] for s in week_sessions)
        }

    def format_time(self, seconds: int) -> str:
        """Format seconds to MM:SS"""
        mins, secs = divmod(int(seconds), 60)
        return f"{mins:02d}:{secs:02d}"

    def format_duration(self, seconds: int) -> str:
        """Format seconds to human readable duration"""
        hours = seconds // 3600
        minutes = (seconds % 3600) // 60
        if hours > 0:
            return f"{hours}h {minutes}m"
        return f"{minutes}m"

    def get_session_color(self) -> str:
        """Get color for current session type"""
        if self.session_type == SessionType.WORK:
            return "red"
        elif self.session_type == SessionType.SHORT_BREAK:
            return "green"
        else:  # LONG_BREAK
            return "blue"

    def get_session_name(self) -> str:
        """Get display name for current session type"""
        if self.session_type == SessionType.WORK:
            return "WORK SESSION"
        elif self.session_type == SessionType.SHORT_BREAK:
            return "SHORT BREAK"
        else:
            return "LONG BREAK"

    def get_session_duration(self) -> int:
        """Get duration for current session type"""
        if self.session_type == SessionType.WORK:
            return WORK_DURATION
        elif self.session_type == SessionType.SHORT_BREAK:
            return SHORT_BREAK_DURATION
        else:
            return LONG_BREAK_DURATION

    def start(self):
        """Start or resume the timer"""
        if not self.is_running:
            self.is_running = True
            self.is_paused = False
            self.start_time = time.time()
            self.current_session_start = datetime.now()
        elif self.is_paused:
            # Resume from pause
            pause_duration = time.time() - self.pause_time
            self.start_time += pause_duration
            self.is_paused = False

    def pause(self):
        """Pause the timer"""
        if self.is_running and not self.is_paused:
            self.is_paused = True
            self.pause_time = time.time()

    def reset(self):
        """Reset current session"""
        self.is_running = False
        self.is_paused = False
        self.time_remaining = self.get_session_duration()
        self.start_time = None
        self.pause_time = None
        self.current_session_start = None

    def skip(self):
        """Skip to next session"""
        # Record incomplete session
        if self.is_running and self.session_type == SessionType.WORK:
            duration = self.get_session_duration() - self.time_remaining
            self.record_session(self.session_type, int(duration), completed=False)
        
        self.next_session()

    def next_session(self):
        """Move to next session"""
        if self.session_type == SessionType.WORK:
            self.completed_pomodoros += 1
            if self.completed_pomodoros % POMODOROS_UNTIL_LONG_BREAK == 0:
                self.session_type = SessionType.LONG_BREAK
            else:
                self.session_type = SessionType.SHORT_BREAK
        else:
            self.session_type = SessionType.WORK

        self.reset()

    def update(self):
        """Update timer state"""
        if self.is_running and not self.is_paused:
            elapsed = time.time() - self.start_time
            self.time_remaining = self.get_session_duration() - elapsed

            if self.time_remaining <= 0:
                # Session complete
                self.time_remaining = 0
                self.is_running = False
                
                # Record completed session
                if self.session_type == SessionType.WORK:
                    self.record_session(self.session_type, self.get_session_duration(), completed=True)
                
                # Play bell sound
                print("\a")  # Terminal bell
                
                # Auto-advance to next session
                self.next_session()

    def create_timer_display(self) -> Layout:
        """Create the timer display layout"""
        layout = Layout()
        
        # Create ASCII art time display
        time_str = self.format_time(self.time_remaining)
        ascii_time = figlet_format(time_str, font="big")
        
        color = self.get_session_color()
        
        # Session info
        session_name = self.get_session_name()
        status = "RUNNING" if (self.is_running and not self.is_paused) else "PAUSED" if self.is_paused else "READY"
        
        # Progress bar
        progress = Progress(
            TextColumn("[bold]{task.description}"),
            BarColumn(bar_width=40),
            TextColumn("[bold]{task.percentage:>3.0f}%"),
        )
        total_duration = self.get_session_duration()
        elapsed = total_duration - self.time_remaining
        task = progress.add_task(f"[{color}]Progress", total=total_duration, completed=elapsed)
        
        # Stats
        today_stats = self.get_today_stats()
        stats_text = Text()
        stats_text.append(f"🍅 Pomodoros Today: {today_stats['sessions']}  ", style="bold cyan")
        stats_text.append(f"⏱️  Productive Time: {self.format_duration(today_stats['time'])}  ", style="bold yellow")
        stats_text.append(f"🔥 Streak: {self.history['stats']['current_streak']} days", style="bold magenta")
        
        # Controls
        controls = Text()
        controls.append("SPACE", style="bold white on blue")
        controls.append(" Start/Pause  ", style="white")
        controls.append("R", style="bold white on blue")
        controls.append(" Reset  ", style="white")
        controls.append("S", style="bold white on blue")
        controls.append(" Skip  ", style="white")
        controls.append("V", style="bold white on blue")
        controls.append(" Stats  ", style="white")
        controls.append("Q", style="bold white on blue")
        controls.append(" Quit", style="white")
        
        # Combine everything
        content = Text()
        content.append(f"\n{session_name} - {status}\n\n", style=f"bold {color}")
        content.append(ascii_time, style=f"bold {color}")
        content.append("\n")
        
        panel_content = Layout()
        panel_content.split_column(
            Layout(Align.center(content), size=12),
            Layout(Align.center(progress), size=3),
            Layout(Align.center(stats_text), size=2),
            Layout(Align.center(Text("\n")), size=1),
            Layout(Align.center(controls), size=2),
        )
        
        return Panel(
            panel_content,
            title=f"[bold {color}]🍅 POMODORO TIMER 🍅[/bold {color}]",
            border_style=color,
            padding=(1, 2)
        )

    def create_stats_display(self) -> Layout:
        """Create the statistics display"""
        today_stats = self.get_today_stats()
        week_stats = self.get_week_stats()
        all_time = self.history["stats"]
        
        # Create tables
        table = Table(title="📊 Productivity Statistics", show_header=True, header_style="bold magenta")
        table.add_column("Period", style="cyan", width=20)
        table.add_column("Sessions", justify="right", style="green")
        table.add_column("Time", justify="right", style="yellow")
        
        table.add_row("Today", str(today_stats["sessions"]), self.format_duration(today_stats["time"]))
        table.add_row("This Week", str(week_stats["sessions"]), self.format_duration(week_stats["time"]))
        table.add_row("All Time", str(all_time["total_sessions"]), self.format_duration(all_time["total_time"]))
        
        # Streak info
        streak_table = Table(show_header=True, header_style="bold magenta")
        streak_table.add_column("Metric", style="cyan", width=20)
        streak_table.add_column("Value", justify="right", style="yellow")
        
        streak_table.add_row("🔥 Current Streak", f"{all_time['current_streak']} days")
        streak_table.add_row("🏆 Best Streak", f"{all_time['best_streak']} days")
        
        if all_time["total_sessions"] > 0:
            avg_per_day = all_time["total_sessions"] / max(1, all_time["current_streak"])
            streak_table.add_row("📈 Avg Sessions/Day", f"{avg_per_day:.1f}")
        
        # Controls
        controls = Text("\n\nPress ", style="white")
        controls.append("ESC", style="bold white on blue")
        controls.append(" or ", style="white")
        controls.append("V", style="bold white on blue")
        controls.append(" to return to timer", style="white")
        
        layout = Layout()
        layout.split_column(
            Layout(Align.center(table), size=10),
            Layout(Align.center(Text("\n")), size=1),
            Layout(Align.center(streak_table), size=8),
            Layout(Align.center(controls), size=4),
        )
        
        return Panel(
            layout,
            title="[bold cyan]🍅 POMODORO STATISTICS 🍅[/bold cyan]",
            border_style="cyan",
            padding=(1, 2)
        )

    def get_display(self) -> Layout:
        """Get current display based on view mode"""
        if self.view_mode == "stats":
            return self.create_stats_display()
        return self.create_timer_display()

    def handle_input(self, key: str):
        """Handle keyboard input"""
        key = key.lower()
        
        if key == ' ':
            if self.is_running and not self.is_paused:
                self.pause()
            else:
                self.start()
        elif key == 'r':
            self.reset()
        elif key == 's':
            self.skip()
        elif key == 'v':
            self.view_mode = "stats" if self.view_mode == "timer" else "timer"
        elif key == 'q':
            return False
        elif key == '\x1b':  # ESC key
            self.view_mode = "timer"
        
        return True

    def run(self):
        """Main run loop"""
        import threading
        import sys
        import tty
        import termios
        
        # Shared state for keyboard input
        self.last_key = None
        self.should_quit = False
        
        def get_key_input():
            """Background thread to capture keyboard input"""
            old_settings = termios.tcgetattr(sys.stdin)
            try:
                tty.setcbreak(sys.stdin.fileno())
                while not self.should_quit:
                    if sys.stdin in select.select([sys.stdin], [], [], 0)[0]:
                        key = sys.stdin.read(1)
                        self.last_key = key
                    time.sleep(0.05)
            finally:
                termios.tcsetattr(sys.stdin, termios.TCSADRAIN, old_settings)
        
        # Start input thread
        import select
        input_thread = threading.Thread(target=get_key_input, daemon=True)
        input_thread.start()
        
        self.console.print("[cyan]Controls: SPACE=Start/Pause | R=Reset | S=Skip | V=Stats | Q=Quit[/cyan]\n")

        with Live(self.get_display(), refresh_per_second=10, console=self.console) as live:
            try:
                while True:
                    self.update()
                    live.update(self.get_display())
                    
                    # Check for keyboard input
                    if self.last_key:
                        key = self.last_key
                        self.last_key = None
                        
                        if not self.handle_input(key):
                            break
                        
                        time.sleep(0.1)  # Debounce
                    
                    time.sleep(0.1)
                    
            except KeyboardInterrupt:
                pass
            finally:
                self.should_quit = True
        
        self.console.print("\n[bold green]Thanks for using Pomodoro Timer! Stay productive! 🍅[/bold green]\n")


def main():
    """Main entry point"""
    timer = PomodoroTimer()
    timer.run()


if __name__ == "__main__":
    main()
