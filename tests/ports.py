"""A free local TCP port for test servers.

Tests must not use fixed ports: two suites (or two sessions) running at once
collide, and a fixed port that another process holds turns a test into a skip
or a false result. Ask the OS for an unused port instead.
"""
import socket


def free_port() -> int:
    """An unused port on 127.0.0.1. A small race remains until the server binds it."""
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]
