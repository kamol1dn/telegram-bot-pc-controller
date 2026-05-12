import asyncio
import time
from datetime import datetime, timedelta
from typing import Optional, Callable, Awaitable

from bot.services.system_info import (
    get_cpu_info, get_ram_info, get_gpu_info, get_battery,
    get_net_io, format_speed, _progress_bar,
)


class MonitorTask:
    """Manages a live monitoring loop for a single chat."""

    def __init__(self):
        self._task: Optional[asyncio.Task] = None
        self._stop_event = asyncio.Event()
        self._wake_locked = False
        self._start_time: Optional[float] = None
        self._duration: float = 30  # seconds
        self._prev_net_io: Optional[dict] = None
        self._prev_net_time: Optional[float] = None

    @property
    def is_running(self) -> bool:
        return self._task is not None and not self._task.done()

    @property
    def is_wake_locked(self) -> bool:
        return self._wake_locked

    def enable_wake_lock(self):
        self._wake_locked = True
        self._duration = 7200  # 2 hours

    def disable_wake_lock(self):
        self._wake_locked = False
        self._duration = 30
        # Reset start time so it stops after 30s from now
        self._start_time = time.time()

    def stop(self):
        self._stop_event.set()

    async def start(
        self,
        update_callback: Callable[[str, bool], Awaitable[None]],
        interval: float = 3.0,
    ):
        """
        Start the monitoring loop.

        Args:
            update_callback: async function(text, is_final) called each tick.
            interval: seconds between updates.
        """
        self._stop_event.clear()
        self._start_time = time.time()
        self._prev_net_io = get_net_io()
        self._prev_net_time = time.time()

        try:
            while not self._stop_event.is_set():
                elapsed = time.time() - self._start_time
                if elapsed >= self._duration:
                    text = self._build_text(elapsed)
                    await update_callback(text, True)
                    break

                text = self._build_text(elapsed)
                await update_callback(text, False)

                # Wait for interval or stop event
                try:
                    await asyncio.wait_for(self._stop_event.wait(), timeout=interval)
                    # If we get here, stop was requested
                    text = self._build_text(elapsed)
                    await update_callback(text, True)
                    break
                except asyncio.TimeoutError:
                    continue
        except asyncio.CancelledError:
            pass
        finally:
            self._task = None

    def _build_text(self, elapsed: float) -> str:
        lines = ["🖥 <b>Live Monitor</b>", "━━━━━━━━━━━━━━━━━━━━━"]

        # CPU
        cpu = get_cpu_info()
        bar = _progress_bar(cpu["percent"])
        lines.append(f"🔲 CPU: {cpu['percent']}% {bar}")

        # RAM
        ram = get_ram_info()
        bar = _progress_bar(ram["percent"])
        lines.append(f"💾 RAM: {ram['percent']}% {bar}  ({ram['used_gb']}/{ram['total_gb']}GB)")

        # GPU
        gpu = get_gpu_info()
        if gpu:
            for g in gpu:
                lines.append(f"🎮 GPU: {g['temperature']}°C  |  {g['load']}%  |  {g['memory_used']:.0f}MB")

        # Battery
        bat = get_battery()
        if bat:
            icon = "🔌" if bat["plugged"] else "🔋"
            bar = _progress_bar(bat["percent"])
            lines.append(f"{icon} Bat: {bat['percent']}% {bar}")

        # Network speed
        current_io = get_net_io()
        current_time = time.time()
        if self._prev_net_io and self._prev_net_time:
            dt = current_time - self._prev_net_time
            if dt > 0:
                up_speed = (current_io["bytes_sent"] - self._prev_net_io["bytes_sent"]) / dt
                dn_speed = (current_io["bytes_recv"] - self._prev_net_io["bytes_recv"]) / dt
                lines.append(f"🌐 Net: ↑ {format_speed(up_speed)}  ↓ {format_speed(dn_speed)}")
        self._prev_net_io = current_io
        self._prev_net_time = current_time

        # Timer info
        remaining = max(0, self._duration - elapsed)
        if self._wake_locked:
            lines.append(f"\n🔒 Wake Lock: {timedelta(seconds=int(remaining))} remaining")
        else:
            lines.append(f"\n⏱ Auto-stop in {int(remaining)}s")

        lines.append(f"<i>Updated: {datetime.now().strftime('%H:%M:%S')}</i>")
        return "\n".join(lines)


# Global registry of active monitors per chat
_active_monitors: dict[int, MonitorTask] = {}


def get_monitor(chat_id: int) -> MonitorTask:
    """Get or create a monitor task for a chat."""
    if chat_id not in _active_monitors:
        _active_monitors[chat_id] = MonitorTask()
    return _active_monitors[chat_id]


def remove_monitor(chat_id: int):
    """Remove a monitor task from registry."""
    if chat_id in _active_monitors:
        _active_monitors[chat_id].stop()
        del _active_monitors[chat_id]
