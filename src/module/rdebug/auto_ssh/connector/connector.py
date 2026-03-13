"""
@文件: connector.py
@作者: 雷小鸥
@日期: 2026/3/12 16:09
@许可: MIT License
@描述: 
@版本: Version 1.0
"""
from typing import List
# noinspection PyPackageRequirements
from paramiko.ssh_exception import AuthenticationException
# noinspection PyPackageRequirements
import paramiko
import io
from ..datasource import ConnectionInfo, AuthInfo
from ..utils import logger


class Connector:
    def __init__(self, ip: str, port: int, username: str):
        self.ssh_client = paramiko.SSHClient()
        self.ssh_client.set_missing_host_key_policy(paramiko.AutoAddPolicy())

        self.ip = ip
        self.port = port
        self.username = username

        logger.info('密码连接成功: %s:%s, 用户: %s', self.ip, self.port, self.username)

    def password_connect(self, password: str):
        self.ssh_client.connect(
            hostname=self.ip,
            port=self.port,
            username=self.username,
            password=password,
            timeout=1
        )

        logger.info('密码连接成功: %s:%s, 用户: %s', self.ip, self.port, self.username)

    def private_key_connect(self, key_info: str, key_type: str, key_fmt: str, passphrase: str = None):
        """
        密钥连接 rdebug

        :param key_info: 密钥路径, 密钥字符串内容, 解析好的密钥
        :param key_type: 密钥加密类型, RSA, ECDSA, ED25519
        :param key_fmt: 密钥格式, 文件, 字符串, 解析好的密钥
        :param passphrase: 密钥密码
        :return: 解析好的密钥
        """
        match (key_type, key_fmt):
            case ('RSA', 'FILE'):
                key = paramiko.RSAKey.from_private_key_file(key_info, password=passphrase)
            case ('ECDSA', 'FILE'):
                key = paramiko.ECDSAKey.from_private_key_file(key_info, password=passphrase)
            case ('ED25519', 'FILE'):
                key = paramiko.Ed25519Key.from_private_key_file(key_info, password=passphrase)
            case ('RSA', 'STR'):
                key = paramiko.RSAKey.from_private_key(io.StringIO(key_info), password=passphrase)
            case ('ECDSA', 'STR'):
                key = paramiko.ECDSAKey.from_private_key(io.StringIO(key_info), password=passphrase)
            case ('ED25519', 'STR'):
                key = paramiko.Ed25519Key.from_private_key(io.StringIO(key_info), password=passphrase)
            case ('KEY', 'KEY'):
                key = key_info
            case _:
                raise ValueError(f'Invalid key format: {key_type} and key type: {key_fmt}')

        # noinspection PyUnboundLocalVariable
        self.ssh_client.connect(
            hostname=self.ip,
            port=self.port,
            username=self.username,
            pkey=key,
            timeout=1
        )

        logger.info('密钥连接成功: %s:%s, 用户: %s, 密钥类型: %s, 密钥格式: %s', self.ip, self.port, self.username,
                    key_type, key_fmt)

        return key

    def reconnect(self, method, authentication):
        match method:
            case 'password':
                self.password_connect(authentication)

            case 'key':
                self.private_key_connect(authentication, 'KEY', 'KEY')

            case _:
                raise ValueError(f'无效的认证方式: {method}')

    @classmethod
    def from_connection_info(cls, conn_info: ConnectionInfo):
        host = conn_info.host
        method = conn_info.method
        credential = conn_info.credential

        connector = cls(host.ip, host.port, credential.username)

        if method == 'key':
            connector.private_key_connect(credential.private_key, credential.key_type, 'STR', credential.passphrase)

            auth_info = AuthInfo(host_id=host.id, method='key', auth_id=credential.id)

        elif method == 'password':
            connector.password_connect(credential.password)

            auth_info = AuthInfo(host_id=host.id, method='password', auth_id=credential.id)

        else:
            raise ValueError(f"未知认证类型: {method}")

        return connector.ssh_client, auth_info

    @classmethod
    def from_connection_infos(cls, conn_infos: List[ConnectionInfo]):
        for conn_info in conn_infos:
            host = conn_info.host
            credential = conn_info.credential

            try:
                ssh_client, auth_info = cls.from_connection_info(conn_info)

                extra_info = ""
                if conn_info.method == 'key':
                    # 判断密钥类型和格式
                    key_fmt = 'STR'
                    extra_info = f", 密钥类型: {credential.key_type}, 密钥格式: {key_fmt}"

                logger.info(
                    'SSH连接成功: %s@%s:%s, 方法: %s%s',
                    credential.username, host.ip, host.port, conn_info.method, extra_info
                )

                return ssh_client, auth_info

            except TimeoutError:
                extra_info = ""
                if conn_info.method == 'key':
                    key_fmt = 'STR' if credential.private_key and credential.private_key.startswith("-----BEGIN") else 'FILE'
                    extra_info = f", 密钥类型: {credential.key_type}, 密钥格式: {key_fmt}"

                logger.warning(
                    'SSH连接超时: %s@%s:%s, 方法: %s%s',
                    credential.username, host.ip, host.port, conn_info.method, extra_info
                )


            except AuthenticationException:
                extra_info = ""
                if conn_info.method == 'key':
                    key_fmt = 'STR' if credential.private_key and credential.private_key.startswith("-----BEGIN") else 'FILE'
                    extra_info = f", 密钥类型: {credential.key_type}, 密钥格式: {key_fmt}"

                logger.warning(
                    'SSH认证被拒绝: %s@%s:%s, 方法: %s%s',
                    credential.username, host.ip, host.port, conn_info.method, extra_info
                )

        raise ConnectionError('未连接成功')
