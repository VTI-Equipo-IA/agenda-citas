"""Verifica que el entorno del curso esté listo.

Uso, desde la raíz del repositorio:
    python scripts/check_setup.py      (en macOS o Linux puede ser python3)

Solo usa la biblioteca estándar, así que funciona antes de instalar dependencias.
"""

import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OK, FAIL = "[OK]   ", "[FALTA]"


def version_of(command: str) -> tuple[int, ...] | None:
    path = shutil.which(command)
    if path is None:
        return None
    try:
        output = subprocess.run(
            [path, "--version"], capture_output=True, text=True, timeout=30
        ).stdout
    except (OSError, subprocess.TimeoutExpired):
        return None
    match = re.search(r"(\d+)\.(\d+)(?:\.(\d+))?", output)
    return tuple(int(part) for part in match.groups(default="0")) if match else ()


def check_tool(name: str, command: str, minimum: tuple[int, ...], hint: str) -> bool:
    found = version_of(command)
    if found is None:
        print(f"{FAIL} {name} no está instalado. {hint}")
        return False
    if found and found < minimum:
        current = ".".join(map(str, found))
        required = ".".join(map(str, minimum))
        print(f"{FAIL} {name} {current} es antiguo. Se necesita {required} o superior. {hint}")
        return False
    print(f"{OK} {name} {'.'.join(map(str, found))}")
    return True


def run_step(name: str, command: list[str], cwd: Path, hint: str) -> bool:
    executable = shutil.which(command[0])
    if executable is None:
        print(f"{FAIL} {name}. {hint}")
        return False
    result = subprocess.run(
        [executable, *command[1:]], cwd=cwd, capture_output=True, text=True, timeout=600
    )
    if result.returncode != 0:
        print(f"{FAIL} {name}. {hint}")
        print("        " + (result.stdout + result.stderr).strip().splitlines()[-1])
        return False
    print(f"{OK} {name}")
    return True


def check_python() -> bool:
    current = sys.version.split()[0]
    if sys.version_info < (3, 12):  # noqa: UP036 (el script corre fuera del entorno de uv)
        print(f"{FAIL} Python 3.12 o superior (tienes {current}). uv puede instalarlo.")
        return False
    print(f"{OK} Python {current}")
    return True


def main() -> int:
    print("Verificando el entorno del curso...\n")
    checks = [check_python()]
    checks += [
        check_tool("git", "git", (2, 0), "Instálalo desde https://git-scm.com"),
        check_tool("uv", "uv", (0, 5), "Instálalo desde https://docs.astral.sh/uv"),
        check_tool("Node.js", "node", (22, 20), "Instala la versión LTS desde https://nodejs.org"),
        check_tool("npm", "npm", (10, 0), "Viene con Node.js."),
        check_tool("OpenCode", "opencode", (2, 0), "Revisa el tutorial de instalación (0.2)."),
        check_tool("OpenSpec", "openspec", (1, 0), "npm install -g @fission-ai/openspec"),
    ]

    print("\nVerificando el proyecto...\n")
    if not (ROOT / "backend" / ".env").exists():
        print(f"{FAIL} backend/.env. Copia backend/.env.example como backend/.env")
        checks.append(False)
    checks.append(
        run_step(
            "Pruebas del backend",
            ["uv", "run", "pytest", "-q"],
            ROOT / "backend",
            "Ejecuta 'uv sync' en backend/ y revisa el error.",
        )
    )
    checks.append(
        run_step(
            "Compilación del frontend",
            ["npm", "run", "typecheck"],
            ROOT / "frontend",
            "Ejecuta 'npm install' en frontend/ y revisa el error.",
        )
    )

    if all(checks):
        print("\nTodo listo. Puedes comenzar el curso.")
        return 0
    print("\nHay elementos pendientes. Corrígelos y vuelve a ejecutar este script.")
    return 1


if __name__ == "__main__":
    sys.exit(main())
