"""
@文件: __init__.py
@作者: 雷小鸥
@日期: 2026/3/11 09:36
@许可: MIT License
@描述: 
@版本: Version 1.0
"""
from pathlib import Path
from typing import overload
from .auto_ssh import HostInfo, KeyLoginInfo, PasswordLoginInfo, auto_connect
from .terminal import SshSession


@overload
def ssh(
        hosts: HostInfo | list[HostInfo] | None = None, keys: KeyLoginInfo | list[KeyLoginInfo] | None = None, passwords: PasswordLoginInfo | list[PasswordLoginInfo] | None = None,
        drop: bool = False, **filters
) -> SshSession:
    """
    传入更新后的数据字典。HostInfo，KeyLoginInfo，PasswordLoginInfo。支持 乱序+缺失

    可以选择更新数据库还是删库重传

    支持过滤
    """
    ...


@overload
def ssh(db_path: Path = None, **filters) -> SshSession:
    """
    传入用户数据库路径，支持过滤
    """
    ...


@overload
def ssh(auth_index: int = None) -> SshSession:
    """
    可以传入之前连接成功的认证索引 -1, -2, -3 ...
    """
    ...


def ssh(*args, **kwargs):
    ssh_client = auto_connect(*args, **kwargs)

    return SshSession(ssh_client)


__all__ = [
    'HostInfo', 'KeyLoginInfo', 'PasswordLoginInfo', 'auto_connect', 'SshSession', 'ssh'
]
