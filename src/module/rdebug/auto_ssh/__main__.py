"""
@文件: __main__.py
@作者: 雷小鸥
@日期: 2026/3/13 12:25
@许可: MIT License
@描述: 
@版本: Version 1.0
"""
from . import HostInfo, KeyLoginInfo, PasswordLoginInfo, auto_connect

hosts: list[HostInfo] = [
    {'name': 'temple', 'ip': 'xxx.xxx.xxx.xxx', 'port': 22, 'remark': ''},
]

passwords: list[PasswordLoginInfo] = [
    {'username': 'temple', 'password': '654312', 'remark': ''},
]

keys: list[KeyLoginInfo] = [
    {'username': 'temple', 'private_key': r'.../...', 'passphrase': '...', 'key_type': 'RSA', 'remark': ''},
]


def main():
    # ssh_client, auth = auto_connect(hosts, keys)

    ssh_client, auth = auto_connect(-1)

    # 查看最后登录用户
    stdin, stdout, stderr = ssh_client.exec_command("last -n 1")
    last_login = stdout.read().decode().strip()
    print("最近登录用户记录：")
    print(last_login)

    # 查看系统版本信息
    stdin, stdout, stderr = ssh_client.exec_command("uname -a")
    system_info = stdout.read().decode().strip()
    print("远程系统信息：")
    print(system_info)


if __name__ == "__main__":
    main()
