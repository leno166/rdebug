"""
@文件: strategy.py
@作者: 雷小鸥
@日期: 2026/3/12 16:28
@许可: MIT License
@描述: 
@版本: Version 1.0
"""
from pathlib import Path
from .connector import Connector
from ..datasource import HostInfo, KeyLoginInfo, PasswordLoginInfo, AuthInfo, ConnectionInfo, SqLiteDataSource
from ..utils import DB_PATH


def history_mod(auth_idx: int):
    sqlit_datasource = SqLiteDataSource(DB_PATH)

    connection_info = sqlit_datasource.get_auth(auth_idx)

    return Connector.from_connection_infos([connection_info])


def data_mod(drop, hosts: list = None, keys: list = None, passwords: list = None, **filters):
    sqlit_datasource = SqLiteDataSource(DB_PATH)

    if drop:
        sqlit_datasource.reset_tables()

    schema_hosts = [HostInfo(**host) for host in hosts]
    schema_keys = [KeyLoginInfo(**key) for key in keys]
    schema_passwords = [PasswordLoginInfo(**password) for password in passwords]

    sqlit_datasource.insert_hosts(schema_hosts)
    sqlit_datasource.insert_keys(schema_keys)
    sqlit_datasource.insert_passwords(schema_passwords)

    connection_infos = sqlit_datasource.get_connections(**filters)

    ssh_client, auth_info = Connector.from_connection_infos(connection_infos)

    sqlit_datasource.save_auth(auth_info)

    return ssh_client, auth_info


def db_mod(db_path: Path, **filters):
    sqlit_datasource = SqLiteDataSource(db_path)

    connection_infos = sqlit_datasource.get_connections(**filters)

    ssh_client, auth_info = Connector.from_connection_infos(connection_infos)

    sqlit_datasource.save_auth(auth_info)

    return ssh_client, auth_info


def default_mod(**filters):
    sqlit_datasource = SqLiteDataSource(DB_PATH)

    connection_infos = sqlit_datasource.get_connections(**filters)

    ssh_client, auth_info = Connector.from_connection_infos(connection_infos)

    sqlit_datasource.save_auth(auth_info)

    return ssh_client, auth_info
