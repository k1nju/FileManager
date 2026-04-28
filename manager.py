import json
import shutil
from pathlib import Path


class FileManager:
    def __init__(self, config_path: str = 'settings.json'):
        self.root = self._load_config(config_path)
        self.current_dir = self.root

        # Создаем корневую директорию, если её нет
        if not self.root.exists():
            self.root.mkdir(parents=True)

    def _load_config(self, config_path: str) -> Path:
        """Загружает путь из конфига и возвращает абсолютный путь Path."""
        with open(config_path, 'r', encoding='utf-8') as f:
            config = json.load(f)
        return Path(config.get("root_directory", "./fs")).resolve()

    def _get_safe_path(self, target_name: str) -> Path:
        """
        Преобразует переданное имя в абсолютный путь и проверяет,
        находится ли оно внутри разрешенной корневой директории.
        """
        target = (self.current_dir / target_name).resolve()
        if not target.is_relative_to(self.root):
            raise PermissionError("Ошибка доступа: попытка выхода за пределы рабочей директории.")
        return target

    # --- Навигация и директории ---

    def list_directory(self) -> list[str]:
        items = []
        for item in self.current_dir.iterdir():
            suffix = "/" if item.is_dir() else ""
            items.append(f"{item.name}{suffix}")
        return sorted(items)

    def go_to_directory(self, folder_name: str):
        target = self._get_safe_path(folder_name)
        if target.is_dir():
            self.current_dir = target
        else:
            raise NotADirectoryError(f"'{folder_name}' не является директорией.")

    def go_up(self):
        parent = self.current_dir.parent
        if parent.is_relative_to(self.root):
            self.current_dir = parent
        else:
            raise PermissionError("Вы уже находитесь в корневой директории.")

    def create_directory(self, folder_name: str):
        target = self._get_safe_path(folder_name)
        target.mkdir(parents=True, exist_ok=True)

    def delete_directory(self, folder_name: str):
        target = self._get_safe_path(folder_name)
        if target.is_dir():
            shutil.rmtree(target)
        else:
            raise NotADirectoryError(f"'{folder_name}' не является директорией.")

    # --- Работа с файлами ---

    def create_file(self, file_name: str):
        target = self._get_safe_path(file_name)
        target.touch(exist_ok=True)

    def read_file(self, file_name: str) -> str:
        target = self._get_safe_path(file_name)
        if target.is_file():
            return target.read_text(encoding='utf-8')
        raise FileNotFoundError(f"Файл '{file_name}' не найден.")
    def write_file(self, file_name: str, content: str):
        target = self._get_safe_path(file_name)
        target.write_text(content, encoding='utf-8')

    def delete_file(self, file_name: str):
        target = self._get_safe_path(file_name)
        if target.is_file():
            target.unlink()
        else:
            raise FileNotFoundError(f"Файл '{file_name}' не найден.")

    def copy_file(self, src_name: str, dst_name: str):
        src = self._get_safe_path(src_name)
        dst = self._get_safe_path(dst_name)
        if src.is_file():
            shutil.copy2(src, dst)
        else:
            raise FileNotFoundError(f"Файл '{src_name}' не найден.")

    def move_file(self, src_name: str, dst_name: str):
        src = self._get_safe_path(src_name)
        dst = self._get_safe_path(dst_name)
        if src.is_file():
            shutil.move(src, dst)
        else:
            raise FileNotFoundError(f"Файл '{src_name}' не найден.")

    def rename(self, old_name: str, new_name: str):
        self.move_file(old_name, new_name) # По сути, перемещение в той же папке