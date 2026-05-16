"""
@文件: main.py
@作者: 雷小鸥
@日期: 2026/3/10 08:47
@许可: MIT License
@描述:
    stubgen -p src.module.rdebug.terminal.sShell.ssh -o ./typings

    Remote debugging helper

    SSH debug runner

    eg1 配置文件，
        session.upload("config.yaml", "/etc/app/config.yaml")
        session.cmd("systemctl restart app")
        session.cmd("tail -n 20 log")

    SSH 剧本执行器入口。

    A tiny tool to run quick SSH scripts using Python or shell.

    核心特点：
        • zero config
        • run python scripts over ssh
        • faster than ansible
        • easier than shell

    用法:
        执行 Python 剧本  rdebug deploy.py

        执行 shell 剧本  rdebug deploy.sh

        执行目录  rdebug books/

@版本: Version 1.0
"""
import argparse
import sys
from pathlib import Path
import importlib.util
from src.logger import setup_logger, logger
import logging

from src.module.rdebug import ssh, SshSession


def simple_exception_handler(exc_type, exc, tb):
    print(f"错误: {exc}")
    sys.exit(1)


# sys.excepthook = simple_exception_handler


def load_config(path: Path):
    config_path = path / "config.py"

    print(config_path)

    if not config_path.exists():
        logger.info(f"未找到配置文件 config.py: {config_path}")
        return None

    spec = importlib.util.spec_from_file_location("config", config_path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)

    if hasattr(mod, 'DONT_LOAD_CONFIG'):
        if mod.DONT_LOAD_CONFIG:
            return None

    return mod


def normal_play(path: Path, session: SshSession):
    globals_dict = {
        "__name__": "__main__",
        "__file__": str(path),
        "session" : session,
        "Path"    : Path,
    }

    codes = path.read_text(encoding="utf-8")

    try:
        exec(codes, globals_dict)
    except Exception as e:
        logger.error(f"❌ 执行剧本出错: {e}")
        raise RuntimeError('❌ 执行剧本出错')


def easy_play(path: Path, session: SshSession):
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line:
            continue

        if line.startswith("#download"):
            parts = line.split(maxsplit=2)

            if len(parts) < 3:
                print("download 格式错误")
                continue

            remote = parts[1]
            local = parts[2]

            session.download(Path(local), remote)

        elif line.startswith("#upload"):
            parts = line.split(maxsplit=2)

            if len(parts) < 3:
                print("upload 格式错误")
                continue

            local = parts[1]
            remote = parts[2]

            session.upload(Path(local), remote)

        elif line.startswith("#"):
            continue

        else:
            session.easy_cmd(line)


def collect_books(path: Path):
    easy_suffix = '.sh'
    normal_suffix = '.py'

    books = []

    def classify_by_suffix(_path: Path):
        if _path.suffix == easy_suffix:
            books.append((_path, 'easy'))
        elif _path.suffix == normal_suffix:
            books.append((_path, 'normal'))

        return

    if path.is_file():
        classify_by_suffix(path)

    elif path.is_dir():
        for file_path in sorted(path.iterdir()):
            if not file_path.is_file():
                continue

            if file_path.name in ['config.py', 'interface.py']:
                continue

            classify_by_suffix(file_path)
    else:
        raise FileNotFoundError(f'路径 {path} 未找到剧本文件（.py, .sh)')

    return books


def main():
    parser = argparse.ArgumentParser(
        description="SSH 剧本执行器\n\nA tiny tool to run quick SSH scripts using Python or shell.",
        epilog="""
核心特点:
  • zero config
  • run python scripts over ssh
  • faster than ansible
  • easier than shell

用法:
  执行 Python 剧本
      playSsh deploy.py

  执行 shell 剧本
      playSsh deploy.sh

  执行目录
      playSsh books/
        """
    )

    parser.add_argument("target", nargs="?", default=".", help="剧本文件或目录")

    args = parser.parse_args()

    config = load_config(APP_DIR)

    if config:
        if getattr(config, 'HOSTS', []) or getattr(config, 'KEYS', []) or getattr(config, 'PASSWORDS', []):
            session = ssh(
                hosts=getattr(config, 'HOSTS', []),
                keys=getattr(config, 'KEYS', []),
                passwords=getattr(config, 'PASSWORDS', []),
            )

        elif getattr(config, 'DATABASE_PATH', None):
            session = ssh(
                db_path=getattr(config, 'DATABASE_PATH', None),
            )

        else:
            raise RuntimeError('配置文件写入有问题')

    else:
        session = ssh()

    target = Path(args.target)

    books = collect_books(target)

    with session:
        for path, mode in books:
            if mode == 'easy':
                easy_play(path, session)
            elif mode == 'normal':
                normal_play(path, session)


APP_DIR = Path.cwd()

setup_logger(APP_DIR)

VISIBLE = [
    'ssh connector',
    'terminal'
]

for name in VISIBLE:
    ext_logger = logging.getLogger(name)
    ext_logger.setLevel(logging.DEBUG)

    for h in logger.handlers:
        ext_logger.addHandler(h)

if __name__ == "__main__":
    main()
