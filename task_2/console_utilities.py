import sys

from colorama import Fore, Style


def read_int(prompt: str, low: int, high: int) -> int:
    '''Ввод команды для действий и движения по менюшкам'''
    while True:
        try:
            raw = input(prompt).strip()
        except EOFError:
            sys.exit(0)
        try:
            value = int(raw)
        except ValueError:
            print(Fore.RED + 'Нужно целое число')
            continue
        if low <= value <= high:
            return value
        print(Fore.RED + f'Введите число от {low} до {high}')


def choice(title: str, options: list, back: str | None = 'Назад') -> int | None:
    '''Выбор из списка опций'''
    print(title)
    if not options:
        print(Fore.RED + 'Нет доступных вариантов')
        return None
    for number, label in enumerate(options, 1):
        print(f'  {number}. {label}')
    if back is None:
        return read_int('> ', 1, len(options)) - 1
    print(Style.BRIGHT + f'  0. {back}')
    number = read_int('> ', 0, len(options))
    return None if number == 0 else number - 1


def pause() -> None:
    '''Чтобы не забивать консоль непонятно чем и сосредоточить внимание на журнале'''
    print(Fore.CYAN + 'Нажмите любую кнопку чтобы продолжить...')
    if sys.stdin.isatty():
        import msvcrt
        msvcrt.getch()
    else:
        input()


def clear_console() -> None:
    if sys.stdout.isatty(): # Чтобы работало в дебаггере, ну вдруг
        print('\x1b[2J\x1b[H', end='') # Грязная магия
        print("\n"*4) # vscode закрывает верхние строки вывода после магии выше командой запуска
    else:
        print("\n"*25) 
