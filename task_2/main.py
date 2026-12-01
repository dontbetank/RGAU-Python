import subprocess
import sys


def ensure_dependencies() -> None:
    missing = False
    try:
        import numpy as np
        import colorama
    except ImportError:
        missing = True
    if not missing:
        return
    try:
        subprocess.check_call([sys.executable, '-m', 'pip', 'install', '-r', 'requirements.txt'])
    except subprocess.CalledProcessError:
        print('Не удалось установить зависимости, завершение.')
        sys.exit(1)


def launch() -> None:
    import menu
    menu.new_game().run()


if __name__ == '__main__':
    ensure_dependencies()
    launch()
