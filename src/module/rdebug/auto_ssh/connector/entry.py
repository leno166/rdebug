"""
@文件: entry.py
@作者: 雷小鸥
@日期: 2026/3/12 14:54
@许可: MIT License
@描述: 
@版本: Version 1.0
"""
from typing import TypedDict, overload, NotRequired
from pathlib import Path
# noinspection PyPackageRequirements
from paramiko import SSHClient
from . import strategy


class HostInfo(TypedDict):
    name: NotRequired[str]
    ip: str
    port: NotRequired[int]
    remark: NotRequired[str]


class KeyLoginInfo(TypedDict):
    username: str
    private_key: NotRequired[str | None]
    passphrase: str
    key_type: str
    remark: NotRequired[str]


class PasswordLoginInfo(TypedDict):
    username: str
    password: str
    remark: NotRequired[str]


@overload
def auto_connect(**filters) -> SSHClient:
    """
    直接用内置的数据库，什么也不传
    """
    pass


@overload
def auto_connect(
        hosts: HostInfo | list[HostInfo] | None = None, keys: KeyLoginInfo | list[KeyLoginInfo] | None = None, passwords: PasswordLoginInfo | list[PasswordLoginInfo] | None = None,
        drop: bool = False, **filters
) -> SSHClient:
    """
    传入更新后的数据字典。HostInfo，KeyLoginInfo，PasswordLoginInfo。支持 乱序+缺失

    可以选择更新数据库还是删库重传

    支持过滤
    """
    pass


@overload
def auto_connect(db_path: Path = None, **filters) -> SSHClient:
    """
    传入用户数据库路径，支持过滤
    """
    pass


@overload
def auto_connect(auth_index: int = None) -> SSHClient:
    """
    可以传入之前连接成功的认证索引 -1, -2, -3 ...
    """
    pass


def auto_connect(*args, **kwargs) -> SSHClient:
    """
    可以有多种连接方式
    """
    # ---------------------------
    # 初始化变量
    # ---------------------------

    hosts: list[HostInfo] = kwargs.pop("hosts", [])
    keys: list[KeyLoginInfo] = kwargs.pop("keys", [])
    passwords: list[PasswordLoginInfo] = kwargs.pop("passwords", [])

    db_path: Path | None = kwargs.pop("db_path", None)
    auth_index: int | None = kwargs.pop("auth_index", None)

    drop: bool = kwargs.pop("drop", False)

    filters = kwargs

    # ---------------------------
    # 解析位置参数
    # ---------------------------

    for arg in args:
        handled = False

        # -------- 历史连接模式 --------
        if isinstance(arg, int):
            if auth_index is not None:
                raise TypeError("auth_index 重复")

            auth_index = arg
            handled = True
            continue

        # -------- 数据库模式 --------
        elif isinstance(arg, Path):
            if db_path is not None:
                raise TypeError("db_path 重复")

            db_path = arg
            handled = True
            continue

        # -------- 数据模式: 单个 dict --------
        elif isinstance(arg, dict):
            if "ip" in arg:
                # noinspection PyTypeChecker
                hosts.append(arg)
                continue
            elif "private_key" in arg:
                # noinspection PyTypeChecker
                keys.append(arg)
                continue
            elif "password" in arg:
                # noinspection PyTypeChecker
                passwords.append(arg)
                continue
            else:
                raise TypeError("无法识别的 dict 参数")

            handled = True

        # -------- 数据模式: 列表 --------
        elif isinstance(arg, list):
            for item in arg:
                if not isinstance(item, dict):
                    raise TypeError(f"列表元素必须是 dict 类型, 但收到 {type(item)}")
                elif "ip" in item:
                    # noinspection PyTypeChecker
                    hosts.append(item)
                    continue
                elif "private_key" in item:
                    # noinspection PyTypeChecker
                    keys.append(item)
                    continue
                elif "password" in item:
                    # noinspection PyTypeChecker
                    passwords.append(item)
                    continue
                else:
                    raise TypeError("无法识别的 dict 参数")
            handled = True

        if not handled:
            raise TypeError(f"不支持的参数类型: {type(arg)}")

    # ---------------------------
    # 最终模式判断
    # ---------------------------

    has_data = bool(hosts or keys or passwords)
    has_db = db_path is not None
    has_history = auth_index is not None
    has_filters = bool(filters)

    # -------- 历史模式 --------
    if has_history:
        if has_data or has_db or drop or has_filters:
            raise TypeError("历史模式不允许其他参数")

        ssh, auth = strategy.history_mod(auth_index)
        return ssh

    # -------- 数据模式 --------
    if has_data:
        if has_history or has_db:
            raise TypeError("字典模式不允许存在 auth_index 或 db_path")

        ssh, auth = strategy.data_mod(drop, hosts=hosts, keys=keys, passwords=passwords, **filters)
        return ssh

    # -------- 数据库模式 --------
    if has_db:
        if has_history:
            raise TypeError("数据库模式不允许存在 auth_index")

        ssh, auth = strategy.db_mod(db_path=db_path, **filters)
        return ssh

    # -------- 无参模式（什么都不传）--------
    if not has_data and not has_db and not has_history:
        ssh, auth = strategy.default_mod(**filters)
        return ssh

    raise AssertionError('入口函数参数无法匹配')
