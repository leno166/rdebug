"""
@文件: __main__.py
@作者: 雷小鸥
@日期: 2026/3/11 09:18
@许可: MIT License
@描述: 
@版本: Version 1.0
"""
from pathlib import Path

from . import App, init_database, WORKING_DIR

# 主机信息： (name, ip, port, remark)
HOST_INFO = [
    ('主机名称', '主机地址', '端口', '备注',),
    ('...', '...', '...', '...',),
]

# 密码登录信息： (username, password, remark)
PASSWORD_INFO = [
    ('用户名', '密码', '备注',),
    ('...', '...', '...'),
]

# 密钥登录信息： (username, key_path, passphrase, remark)
# key_path = USER_PATH / ...
KEY_INFO = [
    ('用户名', '密钥路径', '密钥口令', '备注',),
    ('...', './...', '...', '...',),
]


class CfgMod:
    USER_PATH = WORKING_DIR / '.rdebug'

    HOST_INFO = HOST_INFO
    PASSWORD_INFO = PASSWORD_INFO
    KEY_INFO = KEY_INFO


def main(db_path: Path):
    init_database(db_path, CfgMod)

    app = App(db_path)

    session, ssh, auth = app.auto_connect_from_db()

    with session:
        session.easy_cmd('ls -l')

        with session.cmd('tar -xzf /opt/logs.tar.gz -C /var/log/ syslog') as out:
            for line in out:
                print(line)

        session.download('.', '/opt/logs.tar.gz')

    return session, ssh, auth

