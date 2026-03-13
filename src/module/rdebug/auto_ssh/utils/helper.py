"""
@文件: helper.py
@作者: 雷小鸥
@日期: 2026/3/12 19:13
@许可: MIT License
@描述: 
@版本: Version 1.0
"""
from pathlib import Path
import sys


def get_app_dir(app_name: str) -> Path:
    r"""
    返回跨平台的应用存储目录。
    Windows: %APPDATA%\Python\ssh_connect
    macOS: ~/Library/Application Support/Python/ssh_connect
    Linux: ~/.config/Python/ssh_connect
    """
    if sys.platform == 'win32':
        base = Path.home() / 'AppData' / 'Roaming' / 'Python'
    elif sys.platform == 'darwin':
        base = Path.home() / 'Library' / 'Application Support' / 'Python'
    else:  # Linux / Unix
        base = Path.home() / '.config' / 'Python'

    app_dir = base / app_name
    app_dir.mkdir(parents=True, exist_ok=True)
    return app_dir


APP_DIR = get_app_dir('ssh_connect')
DB_PATH = APP_DIR / 'rdebug.db'
