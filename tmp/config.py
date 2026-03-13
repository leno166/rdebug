"""
@文件: config.py
@作者: 雷小鸥
@日期: 2026/3/10 12:53
@许可: MIT License
@描述: 
@版本: Version 1.0
"""

DONT_LOAD_CONFIG = True

DB_PATH = ''

# 主机信息： (主机名称, 主机地址, 端口, 备注)
HOST_INFO = [
    {'name': '...', 'ip': '127.0.0.1', 'port': 3306, 'remark': ''},
]

# 密钥登录信息： (用户名, 密钥路径, 密钥口令, 密钥类型, 备注)
KEY_INFO = [
    {'username': 'root', 'private_key': r'.../...', 'passphrase': '654312', 'remark': ''},
]

# 密码登录信息： (用户名, 密码, 备注)
PASSWORD_INFO = [
    {'username': 'root', 'password': '654312', 'remark': ''},
]
