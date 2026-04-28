import sys
from manager import FileManager


def print_help():
    print("""
Доступные команды:
  view                 - показать содержимое текущей папки
  enter <имя>          - войти в папку
  back                 - вернуться на уровень выше
  folder+ <имя>        - создать папку
  folder- <имя>        - удалить папку (со всем содержимым)
  file+ <имя>          - создать пустой файл
  read <имя>           - прочитать файл
  write <имя> <текст>  - записать текст в файл (заменит текущий текст)
  file- <имя>          - удалить файл
  copy <src> <dst>     - копировать файл
  move <src> <dst>     - переместить файл
  ren <старое> <новое> - переименовать файл или папку
  help                 - показать эту справку
  exit                 - выход
    """)


def main():
    try:
        fm = FileManager()
    except Exception as e:
        print(f"Ошибка инициализации: {e}")
        sys.exit(1)

    print("=== Добро пожаловать в Python File Manager ===")
    print("Введите 'help' для просмотра команд.")

    while True:
        try:
            # Отображаем текущий относительный путь для удобства
            rel_path = fm.current_dir.relative_to(fm.root)
            prompt = f"[{rel_path}]$ " if str(rel_path) != "." else "[/]$ "

            command_line = input(prompt).strip().split(maxsplit=2)
            if not command_line:
                continue

            cmd = command_line[0].lower()
            args = command_line[1:]
            if cmd == 'exit':
                print("Завершение работы.")
                break
            elif cmd == 'help':
                print_help()
            elif cmd == 'view':
                items = fm.list_directory()
                if items:
                    print("  " + "\n  ".join(items))
                else:
                    print("  (пусто)")
            elif cmd == 'enter' and len(args) == 1:
                fm.go_to_directory(args[0])
            elif cmd == 'back':
                fm.go_up()
            elif cmd == 'folder+' and len(args) == 1:
                fm.create_directory(args[0])
                print(f"Папка '{args[0]}' создана.")
            elif cmd == 'folder-' and len(args) == 1:
                fm.delete_directory(args[0])
                print(f"Папка '{args[0]}' удалена.")
            elif cmd == 'file+' and len(args) == 1:
                fm.create_file(args[0])
                print(f"Файл '{args[0]}' создан.")
            elif cmd == 'read' and len(args) == 1:
                content = fm.read_file(args[0])
                print(f"\n--- Содержимое {args[0]} ---\n{content}\n-----------------------------")
            elif cmd == 'write' and len(args) >= 2:
                # args[0] - имя файла, args[1] - текст (так как maxsplit=2)
                fm.write_file(args[0], args[1])
                print(f"Записано в '{args[0]}'.")
            elif cmd == 'file-' and len(args) == 1:
                fm.delete_file(args[0])
                print(f"Файл '{args[0]}' удален.")
            elif cmd == 'copy' and len(args) == 2:
                fm.copy_file(args[0], args[1])
                print("Скопировано.")
            elif cmd == 'move' and len(args) == 2:
                fm.move_file(args[0], args[1])
                print("Перемещено.")
            elif cmd == 'ren' and len(args) == 2:
                fm.rename(args[0], args[1])
                print("Переименовано.")
            else:
                print("Неизвестная команда или неверное количество аргументов. Введите 'help'.")

        except PermissionError as e:
            print(f"[-] {e}")
        except FileNotFoundError as e:
            print(f"[-] {e}")
        except NotADirectoryError as e:
            print(f"[-] {e}")
        except Exception as e:
            print(f"[-] Системная ошибка: {e}")

if __name__ == '__main__':
    main()