"""Docker discovery fixture for tests that exercise setup but never run a container."""

import os
from contextlib import contextmanager
from pathlib import Path
import socket
from tempfile import TemporaryDirectory
from unittest.mock import patch


@contextmanager
def offline_docker(directory):
    """Provide a real Unix socket path and a CLI that rejects any invocation.

    Keep binary discovery and socket validation active. If a test unexpectedly
    tries to execute Docker, the fixture fails the command even on hosts with
    a working Docker engine.
    """
    directory = Path(directory).resolve()
    endpoint = directory / "docker.sock"
    with TemporaryDirectory(dir=directory) as bin_dir, socket.socket(socket.AF_UNIX) as listener:
        executable = Path(bin_dir) / "docker"
        executable.write_text(
            '#!/bin/sh\nprintf "%s\\n" "Offline fixture attempted to run Docker" >&2\nexit 1\n',
            encoding="utf-8",
        )
        executable.chmod(0o700)
        listener.bind(str(endpoint))
        try:
            path = os.pathsep.join((bin_dir, os.environ.get("PATH", os.defpath)))
            with patch.dict(os.environ, {"PATH": path}):
                yield {
                    "docker_host": f"unix://{endpoint}",
                    "python_image": "python@sha256:" + "a" * 64,
                }
        finally:
            endpoint.unlink()
