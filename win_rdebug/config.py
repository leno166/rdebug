"""
@文件: config.py
@作者: 雷小鸥
@日期: 2026/3/10 12:53
@许可: MIT License
@描述: 
@版本: Version 1.0
"""

DONT_LOAD_CONFIG = True  # True 不加载配置； False 加载配置

DB_PATH = ''  # 自定义数据库路径 sqlite

# 主机信息： (主机名称, 主机地址, 端口, 备注)  不需要请注释
HOST_INFO = [
    {'name': 'xx', 'ip': '101.34.86.243', 'port': 22, 'remark': ''},
]

# 密钥登录信息： (用户名, 密钥路径, 密钥口令, 密钥类型, 备注)  不需要请注释
KEY_INFO = [
    {'username': 'ubuntu', 'private_key': r'C:\Users\16678\Documents\wokflow\rdebug\win_rdebug\leno_tencent_cloud.pem', 'passphrase': '', 'remark': ''},
]

# # 密码登录信息： (用户名, 密码, 备注)  不需要请注释
# PASSWORD_INFO = [
#     {'username': 'root', 'password': '654312', 'remark': ''},
# ]
