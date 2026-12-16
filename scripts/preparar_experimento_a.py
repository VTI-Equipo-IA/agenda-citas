"""Prepara la rama de la parte A del experimento (unidad 3.5).

Quita de la rama actual todo lo que le da al agente el contexto de OpenSpec, para
que trabaje solo con tu instrucción. No toca el código ni las pruebas.

Uso, desde la raíz del repositorio y en una rama nueva creada desde main:
    git switch -c experimento-a
    python scripts/preparar_experimento_a.py      (en macOS o Linux puede ser python3)

Solo usa la biblioteca estándar.
"""

import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FOLDERS = [".opencode/commands", ".opencode/skills", "openspec"]
SPEC_RULE = "en la especificación o en la tarea pedida"


def current_branch() -> str:
    result = subprocess.run(
        ["git", "branch", "--show-current"], cwd=ROOT, capture_output=True, text=True
    )
    return result.stdout.strip()


def remove_folders() -> list[str]:
    removed = []
    for name in FOLDERS:
        folder = ROOT / name
        if folder.exists():
            shutil.rmtree(folder)
            removed.append(f"Se eliminó la carpeta {name}/")
    return removed


def clean_agents_file() -> list[str]:
    path = ROOT / "AGENTS.md"
    if not path.exists():
        return []
    original = path.read_text(encoding="utf-8")
    lines = [line for line in original.splitlines() if "openspec" not in line.lower()]
    text = "\n".join(lines).replace(SPEC_RULE, "en la tarea pedida") + "\n"
    if text == original:
        return []
    path.write_text(text, encoding="utf-8", newline="\n")
    return ["Se quitaron de AGENTS.md las referencias a las especificaciones"]


def clean_ci_workflow() -> list[str]:
    path = ROOT / ".github" / "workflows" / "ci.yml"
    if not path.exists():
        return []
    original = path.read_text(encoding="utf-8")
    # El trabajo "specs" va desde su nombre hasta el siguiente trabajo o el fin del archivo.
    text = re.sub(r"\n  specs:\n(?:(?:    .*)?\n)*", "\n", original).rstrip("\n") + "\n"
    if text == original:
        return []
    path.write_text(text, encoding="utf-8", newline="\n")
    return ["Se quitó de GitHub Actions la validación de especificaciones"]


def main() -> int:
    branch = current_branch()
    if branch in ("main", "master", ""):
        print("Este script no se ejecuta en la rama principal.")
        print("Crea primero la rama de la parte A, por ejemplo con 'git switch -c experimento-a'.")
        return 1

    changes = remove_folders() + clean_agents_file() + clean_ci_workflow()
    if not changes:
        print(f"La rama '{branch}' ya estaba preparada. No se cambió nada.")
        return 0

    print(f"Rama '{branch}' preparada para la parte A.\n")
    for change in changes:
        print(f"- {change}")
    print("\nRevisa los cambios con 'git status' y guárdalos antes de empezar.")
    print('    git add -A && git commit -m "Preparar la rama de la parte A"')
    return 0


if __name__ == "__main__":
    sys.exit(main())
