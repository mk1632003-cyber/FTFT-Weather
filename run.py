import os
import shutil
import socket
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
FRONTEND_DIR = ROOT / "frontend"
BACKEND_DIR = ROOT / "backend"


def run_command(command, cwd):
    print(f"Running: {' '.join(command)} in {cwd}")
    completed = subprocess.run(command, cwd=cwd, check=True)
    return completed.returncode


def find_free_port(start_port: int = 8000, max_port: int = 8100) -> int:
    for port in range(start_port, max_port):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            try:
                sock.bind(("127.0.0.1", port))
                return port
            except OSError:
                continue
    raise RuntimeError(f"No available port found between {start_port} and {max_port}.")


def ensure_npm():
    npm_executable = "npm.cmd" if os.name == "nt" else "npm"
    if shutil.which(npm_executable) is None:
        raise RuntimeError("npm is required to build the frontend. Please install Node.js and npm.")
    return npm_executable


if __name__ == "__main__":
    try:
        npm_executable = ensure_npm()

        print("\n1) Building frontend...")
        run_command([npm_executable, "run", "build"], cwd=FRONTEND_DIR)

        port = find_free_port(8000, 8100)
        print(f"\n2) Starting backend server on http://127.0.0.1:{port}...")
        python_executable = sys.executable
        run_command(
            [
                python_executable,
                "-m",
                "uvicorn",
                "main:app",
                "--host",
                "127.0.0.1",
                "--port",
                str(port),
            ],
            cwd=BACKEND_DIR,
        )
    except subprocess.CalledProcessError as error:
        print(f"Command failed with exit code {error.returncode}.")
        sys.exit(error.returncode)
    except Exception as exc:
        print(f"Error: {exc}")
        sys.exit(1)
