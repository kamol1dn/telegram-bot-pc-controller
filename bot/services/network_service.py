import asyncio
import socket


async def run_speedtest() -> str:
    """Run speedtest-cli and return formatted results."""
    try:
        proc = await asyncio.create_subprocess_exec(
            "speedtest-cli", "--simple",
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
        )
        stdout, stderr = await asyncio.wait_for(proc.communicate(), timeout=60)
        if proc.returncode == 0:
            return stdout.decode().strip()
        return f"Error: {stderr.decode().strip()}"
    except FileNotFoundError:
        return "speedtest-cli not found. Install: pip install speedtest-cli"
    except asyncio.TimeoutError:
        return "Speedtest timed out (60s)"


async def run_ping(host: str, count: int = 4) -> str:
    """Ping a host and return results."""
    try:
        proc = await asyncio.create_subprocess_exec(
            "ping", "-n", str(count), host,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
        )
        stdout, stderr = await asyncio.wait_for(proc.communicate(), timeout=30)
        output = stdout.decode("utf-8", errors="replace").strip()
        lines = output.split("\n")
        if len(lines) > 15:
            output = "\n".join(lines[:5] + ["..."] + lines[-5:])
        return output
    except asyncio.TimeoutError:
        return "Ping timed out (30s)"
    except Exception as e:
        return f"Error: {e}"


def check_port_sync(host: str, port: int, timeout: float = 5) -> bool:
    """Check if a port is open."""
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.settimeout(timeout)
    try:
        return sock.connect_ex((host, port)) == 0
    finally:
        sock.close()


async def check_port(host: str, port: int) -> bool:
    loop = asyncio.get_event_loop()
    return await loop.run_in_executor(None, check_port_sync, host, port, 5)


async def get_connections(limit: int = 15) -> list[dict]:
    """Get active network connections."""
    import psutil
    conns = []
    for c in psutil.net_connections(kind="inet"):
        try:
            conns.append({
                "local": f"{c.laddr.ip}:{c.laddr.port}" if c.laddr else "-",
                "remote": f"{c.raddr.ip}:{c.raddr.port}" if c.raddr else "-",
                "status": c.status,
                "pid": c.pid,
            })
        except Exception:
            continue
    conns.sort(key=lambda x: (x["status"] != "ESTABLISHED", x["status"]))
    return conns[:limit]


async def scan_wifi() -> str:
    """Scan nearby Wi-Fi networks (Windows)."""
    try:
        proc = await asyncio.create_subprocess_exec(
            "netsh", "wlan", "show", "networks", "mode=bssid",
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
        )
        stdout, _ = await asyncio.wait_for(proc.communicate(), timeout=15)
        output = stdout.decode("utf-8", errors="replace").strip()
        if len(output) > 3500:
            output = output[:3500] + "\n..."
        return output or "No networks found or Wi-Fi disabled"
    except asyncio.TimeoutError:
        return "Wi-Fi scan timed out"
    except Exception as e:
        return f"Error: {e}"
