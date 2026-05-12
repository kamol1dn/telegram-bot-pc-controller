import asyncio
import platform
import socket
from datetime import datetime, timedelta
from typing import Optional

import psutil

try:
    import GPUtil
    HAS_GPU = True
except ImportError:
    HAS_GPU = False

import aiohttp


def get_cpu_info() -> dict:
    """Get CPU usage and frequency."""
    freq = psutil.cpu_freq()
    return {
        "percent": psutil.cpu_percent(interval=0.5),
        "per_cpu": psutil.cpu_percent(interval=0, percpu=True),
        "cores_physical": psutil.cpu_count(logical=False),
        "cores_logical": psutil.cpu_count(logical=True),
        "freq_current": round(freq.current, 0) if freq else None,
        "freq_max": round(freq.max, 0) if freq else None,
    }


def get_ram_info() -> dict:
    """Get RAM usage."""
    mem = psutil.virtual_memory()
    return {
        "total_gb": round(mem.total / (1024 ** 3), 1),
        "used_gb": round(mem.used / (1024 ** 3), 1),
        "available_gb": round(mem.available / (1024 ** 3), 1),
        "percent": mem.percent,
    }


def get_disk_info() -> list[dict]:
    """Get disk usage for all partitions."""
    disks = []
    for part in psutil.disk_partitions():
        try:
            usage = psutil.disk_usage(part.mountpoint)
            disks.append({
                "device": part.device,
                "mountpoint": part.mountpoint,
                "total_gb": round(usage.total / (1024 ** 3), 1),
                "used_gb": round(usage.used / (1024 ** 3), 1),
                "free_gb": round(usage.free / (1024 ** 3), 1),
                "percent": usage.percent,
            })
        except PermissionError:
            continue
    return disks


def get_gpu_info() -> Optional[list[dict]]:
    """Get GPU info (NVIDIA only via GPUtil)."""
    if not HAS_GPU:
        return None
    try:
        gpus = GPUtil.getGPUs()
        if not gpus:
            return None
        return [
            {
                "id": gpu.id,
                "name": gpu.name,
                "load": round(gpu.load * 100, 1),
                "memory_used": round(gpu.memoryUsed, 0),
                "memory_total": round(gpu.memoryTotal, 0),
                "temperature": gpu.temperature,
            }
            for gpu in gpus
        ]
    except Exception:
        return None


def get_battery() -> Optional[dict]:
    """Get battery status."""
    bat = psutil.sensors_battery()
    if bat is None:
        return None
    return {
        "percent": round(bat.percent, 1),
        "plugged": bat.power_plugged,
        "secs_left": bat.secsleft if bat.secsleft != psutil.POWER_TIME_UNLIMITED else None,
    }


def get_uptime() -> dict:
    """Get system uptime."""
    boot = datetime.fromtimestamp(psutil.boot_time())
    uptime = datetime.now() - boot
    return {
        "boot_time": boot.strftime("%Y-%m-%d %H:%M:%S"),
        "uptime": str(timedelta(seconds=int(uptime.total_seconds()))),
    }


def get_top_processes(n: int = 10) -> list[dict]:
    """Get top N processes by CPU usage."""
    procs = []
    for proc in psutil.process_iter(["pid", "name", "cpu_percent", "memory_percent"]):
        try:
            info = proc.info
            procs.append({
                "pid": info["pid"],
                "name": info["name"],
                "cpu": info["cpu_percent"] or 0,
                "ram": round(info["memory_percent"] or 0, 1),
            })
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue
    procs.sort(key=lambda x: x["cpu"], reverse=True)
    return procs[:n]


def get_local_ips() -> list[str]:
    """Get all local IP addresses."""
    ips = []
    for iface_name, iface_addrs in psutil.net_if_addrs().items():
        for addr in iface_addrs:
            if addr.family == socket.AF_INET and not addr.address.startswith("127."):
                ips.append(f"{iface_name}: {addr.address}")
    return ips


async def get_public_ip() -> str:
    """Get public IP via httpbin."""
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get("https://httpbin.org/ip", timeout=aiohttp.ClientTimeout(total=5)) as resp:
                data = await resp.json()
                return data.get("origin", "Unknown")
    except Exception:
        return "Unable to fetch"


def get_net_io() -> dict:
    """Get current network I/O counters."""
    counters = psutil.net_io_counters()
    return {
        "bytes_sent": counters.bytes_sent,
        "bytes_recv": counters.bytes_recv,
    }


def format_bytes(b: float) -> str:
    """Format bytes to human-readable string."""
    for unit in ["B", "KB", "MB", "GB", "TB"]:
        if b < 1024:
            return f"{b:.1f} {unit}"
        b /= 1024
    return f"{b:.1f} PB"


def format_speed(bps: float) -> str:
    """Format bytes/sec to human-readable speed."""
    return f"{format_bytes(bps)}/s"


def build_stats_text() -> str:
    """Build a comprehensive stats text block."""
    lines = ["📊 <b>System Stats</b>", "━━━━━━━━━━━━━━━━━━━━━"]

    # CPU
    cpu = get_cpu_info()
    bar = _progress_bar(cpu["percent"])
    lines.append(f"🔲 <b>CPU:</b> {cpu['percent']}% {bar}")
    if cpu["freq_current"]:
        lines.append(f"   ⏱ {cpu['freq_current']:.0f} MHz / {cpu['freq_max']:.0f} MHz")
    lines.append(f"   🧩 {cpu['cores_physical']}C / {cpu['cores_logical']}T")

    # RAM
    ram = get_ram_info()
    bar = _progress_bar(ram["percent"])
    lines.append(f"\n💾 <b>RAM:</b> {ram['percent']}% {bar}")
    lines.append(f"   {ram['used_gb']} / {ram['total_gb']} GB")

    # GPU
    gpu = get_gpu_info()
    if gpu:
        for g in gpu:
            lines.append(f"\n🎮 <b>GPU:</b> {g['name']}")
            lines.append(f"   🌡 {g['temperature']}°C  |  📈 {g['load']}%")
            lines.append(f"   💾 {g['memory_used']:.0f} / {g['memory_total']:.0f} MB")

    # Disks
    disks = get_disk_info()
    for d in disks:
        bar = _progress_bar(d["percent"])
        lines.append(f"\n💿 <b>{d['device']}</b> {bar}")
        lines.append(f"   {d['used_gb']} / {d['total_gb']} GB ({d['percent']}%)")

    # Battery
    bat = get_battery()
    if bat:
        icon = "🔌" if bat["plugged"] else "🔋"
        bar = _progress_bar(bat["percent"])
        status = "Charging" if bat["plugged"] else "Discharging"
        lines.append(f"\n{icon} <b>Battery:</b> {bat['percent']}% {bar}")
        time_left = ""
        if bat["secs_left"] and not bat["plugged"]:
            time_left = f" — {timedelta(seconds=bat['secs_left'])}"
        lines.append(f"   {status}{time_left}")

    # Uptime
    up = get_uptime()
    lines.append(f"\n⏰ <b>Uptime:</b> {up['uptime']}")
    lines.append(f"   Booted: {up['boot_time']}")

    return "\n".join(lines)


def _progress_bar(percent: float, length: int = 10) -> str:
    """Create a text progress bar."""
    filled = int(length * percent / 100)
    empty = length - filled
    bar = "█" * filled + "░" * empty
    return f"[{bar}]"
