"""
@文件: connector.py
@作者: 雷小鸥
@日期: 2026/3/12 16:09
@许可: MIT License
@描述: 
@版本: Version 1.0
"""
from typing import NamedTuple, overload
# noinspection PyPackageRequirements
from paramiko.ssh_exception import AuthenticationException
# noinspection PyPackageRequirements
import paramiko
from logging import getLogger
import io

logger = getLogger(__name__)


class HostInfo(NamedTuple):
    id: int
    name: str
    ip: str
    port: int
    remark: str


class KeyLoginInfo(NamedTuple):
    id: int
    name: str
    username: str
    type: str
    private_key: str
    passphrase: str | None
    remark: str


class PasswordLoginInfo(NamedTuple):
    id: int
    name: str
    username: str
    password: str
    remark: str


class SshConnector:
    def __init__(self, timeout: int = 1):
        self.ssh_client = paramiko.SSHClient()
        self.ssh_client.set_missing_host_key_policy(paramiko.AutoAddPolicy())

        self.host_info: HostInfo | None = None

        self.auth_info: KeyLoginInfo | PasswordLoginInfo | None = None

        self.timeout = timeout

    def __del__(self):
        self.close()

    @staticmethod
    def _load_key_from_info(key_info: KeyLoginInfo):
        key_classes = (paramiko.RSAKey, paramiko.Ed25519Key, paramiko.ECDSAKey)

        for key_class in key_classes:
            try:
                if key_info.type in ('path', 'file'):
                    # 从文件读取私钥
                    return key_class.from_private_key_file(
                        key_info.private_key,
                        password=key_info.passphrase
                    )
                else:
                    # 从字符串读取私钥
                    key_file = io.StringIO(key_info.private_key)
                    return key_class.from_private_key(
                        key_file,
                        password=key_info.passphrase
                    )

            except Exception as e:
                # 关键：尝试下一个类型
                logger.debug("尝试 %s 失败: %s", key_class.__name__, e)

        # 所有类型都失败
        logger.error("无法解析私钥（id=%s, name=%s）", key_info.id, key_info.name)
        return None

    def connect(self, host_infos: list[HostInfo], key_infos: list[KeyLoginInfo] = None, password_infos: list[PasswordLoginInfo] = None):
        self.host_info, self.auth_info = None, None

        for host_info in host_infos:
            logger.info('尝试连接主机 %s [%s] %s:%s (%s)', host_info.name, host_info.id, host_info.ip, host_info.port, host_info.remark)

            if key_infos:

                for key_info in key_infos:
                    pkey = self._load_key_from_info(key_info)
                    if pkey is None:
                        continue

                    self.close()

                    try:
                        self.ssh_client.connect(
                            hostname=host_info.ip,
                            port=host_info.port,
                            username=key_info.username,
                            pkey=pkey,
                            timeout=self.timeout,
                        )

                        self.host_info, self.auth_info = host_info, key_info

                        logger.info('密钥登录成功。序号：%s, 密钥名: %s，用户: %s，备注: %s', key_info.id, key_info.name, key_info.username, key_info.remark)

                        return


                    except AuthenticationException:
                        logger.info('认证失败。序号：%s, 密钥名: %s，用户: %s，备注: %s', key_info.id, key_info.name, key_info.username, key_info.remark)

                    except TimeoutError:
                        logger.info('连接超时。序号：%s, 密钥名: %s，用户: %s，备注: %s', key_info.id, key_info.name, key_info.username, key_info.remark)

            if password_infos:
                for password_info in password_infos:

                    self.close()

                    try:
                        self.ssh_client.connect(
                            hostname=host_info.ip,
                            port=host_info.port,
                            username=password_info.username,
                            password=password_info.password,
                            timeout=self.timeout,
                        )

                        self.host_info = host_info
                        self.auth_info = password_info

                        logger.info('密码登录成功。序号：%s, 登录名: %s，用户: %s，备注: %s', password_info.id, password_info.name, password_info.username, password_info.remark)

                        return

                    except AuthenticationException:
                        logger.info('密码认证失败。序号：%s, 登录名: %s，用户: %s，备注: %s', password_info.id, password_info.name, password_info.username, password_info.remark)

                    except TimeoutError:
                        logger.info('连接超时。序号：%s, 登录名: %s，用户: %s，备注: %s', password_info.id, password_info.name, password_info.username, password_info.remark)

        raise ConnectionError('所有连接均失败')

    def reconnect(self):
        if not self.host_info or not self.auth_info:
            raise RuntimeError('尚无成功连接，无法重连')

        self.close()
        self.ssh_client = paramiko.SSHClient()
        self.ssh_client.set_missing_host_key_policy(paramiko.AutoAddPolicy())

        if isinstance(self.auth_info, PasswordLoginInfo):
            self.ssh_client.connect(
                hostname=self.host_info.ip,
                port=self.host_info.port,
                username=self.auth_info.username,
                password=self.auth_info.password,
                timeout=self.timeout,
            )
            logger.info(
                '重连成功（密码）。主机：%s [%s] %s:%s (%s)，登录信息：序号:%s, 密钥名:%s, 用户:%s, 备注:%s',
                self.host_info.name, self.host_info.id, self.host_info.ip, self.host_info.port, self.host_info.remark, self.auth_info.id, self.auth_info.name, self.auth_info.username, self.auth_info.remark,
            )

        else:
            pkey = self._load_key_from_info(self.auth_info)
            self.ssh_client.connect(
                hostname=self.host_info.ip,
                port=self.host_info.port,
                username=self.auth_info.username,
                pkey=pkey,
                timeout=self.timeout,
            )
            logger.info(
                '重连成功（密钥）。主机：%s [%s] %s:%s (%s)，登录信息：序号:%s, 登录名:%s, 用户:%s, 备注:%s',
                self.host_info.name, self.host_info.id, self.host_info.ip, self.host_info.port, self.host_info.remark, self.auth_info.id, self.auth_info.name, self.auth_info.username, self.auth_info.remark,
            )

    def close(self):
        self.ssh_client.close()


_global_connector = None


@overload
def auto_connect(
        *,
        hosts: list[HostInfo],
        keys: list[KeyLoginInfo],
        passwords: None = ...,
        timeout: int = ...
) -> paramiko.SSHClient:
    ...


@overload
def auto_connect(
        *,
        hosts: list[HostInfo],
        keys: None = ...,
        passwords: list[PasswordLoginInfo],
        timeout: int = ...
) -> paramiko.SSHClient:
    ...


@overload
def auto_connect(
        hosts: list[HostInfo],
        keys: list[KeyLoginInfo],
        passwords: list[PasswordLoginInfo],
) -> paramiko.SSHClient: ...


@overload
def auto_connect() -> paramiko.SSHClient: ...


def auto_connect(
        *,
        hosts: list[HostInfo] | None = None,
        keys: list[KeyLoginInfo] | None = None,
        passwords: list[PasswordLoginInfo] | None = None,
        timeout: int = 3,
) -> paramiko.SSHClient:
    global _global_connector

    # ---------------------------
    # 重连模式
    # ---------------------------
    if hosts is None and keys is None and passwords is None:
        if _global_connector is None:
            raise RuntimeError("尚未建立连接，无法重连")

        assert isinstance(_global_connector, SshConnector)
        _global_connector.reconnect()
        return _global_connector.ssh_client

    # ---------------------------
    # 参数校验
    # ---------------------------
    if not hosts:
        raise TypeError("必须提供 hosts")

    if not (keys or passwords):
        raise TypeError("必须提供 keys 或 passwords")

    # ---------------------------
    # 执行连接
    # ---------------------------
    connector = SshConnector(timeout=timeout)

    connector.connect(
        host_infos=hosts,
        key_infos=keys,
        password_infos=passwords
    )

    ssh = connector.ssh_client

    # ---------------------------
    # 保存全局连接（用于重连）
    # ---------------------------
    _global_connector = connector

    # ---------------------------
    # 挂上下文（可选）
    # ---------------------------
    ssh._host_info = connector.host_info
    ssh._auth_info = connector.auth_info
    ssh._auth_type = (
        "key" if isinstance(connector.auth_info, KeyLoginInfo)
        else "password"
    )

    return ssh


if __name__ == '__main__':
    def action(ssh_client):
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


    import logging

    logging.getLogger("paramiko").setLevel(logging.ERROR)
    logging.basicConfig(level=logging.DEBUG, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')

    host_infos_ = [
        HostInfo(1, '2221', 'localhost', 2223, ''),
    ]

    password_infos_ = [
        PasswordLoginInfo(1, 'test空', 'test', '', ''),
        PasswordLoginInfo(2, 'test123', 'test', '123', ''),
        PasswordLoginInfo(3, 'test同', 'test', 'test', ''),
    ]

    key_infos_ = [
        KeyLoginInfo(1, 'test key ed25519', 'test', 'file', r'D:\Project\ssh-lab\private_key\openssh_new_ed25519\id_openssh_new', 'ed25519', ''),
    ]

    ssh_client_ = auto_connect(hosts=host_infos_, keys=key_infos_)

    for _ in range(10):
        ssh_client_ = auto_connect()

        action(ssh_client_)
