"""
@文件: rdebug.py
@作者: 雷小鸥
@日期: 2025/12/11 16:04
@许可: MIT License
@描述: 
@版本: Version 1.0
"""
# noinspection PyPackageRequirements
import paramiko
import time
from pathlib import Path
# noinspection PyPackageRequirements
from tqdm import tqdm
from pathlib import PurePosixPath

from ..core import Ipc, TerminalManager, SshServer, TerminalCommand, logger


class SshSession:
    def __init__(self, ssh_client: paramiko.SSHClient):
        self._ssh_client = ssh_client
        self._ssh_server = SshServer(ssh_client, 'xterm', 1000, 1000)
        self._manager = TerminalManager(self._ssh_server, self._ssh_server, True)

        self._ipc_slave = None

        self._terminal_in = self._manager.terminal_in



    def __enter__(self):
        if not self._manager.running:
            self._manager.start(no_in=True)

        if not self._ipc_slave:
            self._ipc_slave = Ipc(self._manager.ipc.pipe_name)
            self._ipc_slave.create_slave_pipe()

        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self._manager.terminal_in.input = '^C'
        if self._ipc_slave:
            self._ipc_slave.clear()
        time.sleep(0.1)

    def cmd(self, cmd: str, timeout: float = 20):
        return TerminalCommand(self._manager, self._ipc_slave, cmd, timeout)

    def pwd(self):
        path = None
        with self.cmd('pwd') as iterator:
            for line in iterator:
                if line.strip():
                    path = line.strip()

        return path

    def _resolve_path(self, path: str):
        if path.startswith('/'):
            return path

        current_dir = self.pwd()
        if current_dir is None:
            return '/' + path

        full_path = str((PurePosixPath(current_dir) / path).as_posix())
        logger.debug(f'完整路径：{full_path}')
        return full_path

    def _transfer(self, *, total_size: int, desc: str, timeout: float, action, rollback):
        success = False
        sftp = self._ssh_server.client.open_sftp()

        try:
            with tqdm(total=total_size, unit="B", unit_scale=True, desc=desc) as pbar:
                last_progress = time.monotonic()

                def callback(transferred, _):
                    nonlocal last_progress

                    now = time.monotonic()

                    if transferred != pbar.n:
                        last_progress = now

                    if now - last_progress > timeout:
                        raise TimeoutError(
                            f"传输超时 ({now}s - {last_progress}s > {timeout}s)"
                        )

                    pbar.update(transferred - pbar.n)

                action(sftp, callback)

                success = True

        finally:
            if not success:
                try:
                    rollback(sftp)
                except Exception as e:
                    logger.warning(f"回滚失败: {e}")

            sftp.close()

        return success

    def download(self, local: Path, remote: str, timeout: float = 600):
        """
        若长时间完全无数据传输，可能无法自动超时
        """
        local = Path(local)
        local.parent.mkdir(parents=True, exist_ok=True)

        remote_path = self._resolve_path(remote)

        sftp = self._ssh_server.client.open_sftp()
        remote_size = sftp.stat(remote_path).st_size
        sftp.close()

        try:
            self._transfer(
                total_size=remote_size,
                desc=f"下载 {remote_path}",
                timeout=timeout,
                action=lambda _sftp, cb: _sftp.get(remote_path, str(local), callback=cb),
                rollback=lambda _sftp: local.exists() and local.unlink(),
            )

        except TimeoutError as e:
            logger.error(f"下载超时: {e}")
            raise
        except Exception as e:
            logger.error(f"下载失败: {e}")
            raise

        logger.info(f"✅ 下载完成: {remote_path} -> {local}")

    def upload(self, local: Path, remote: str, timeout: float = 600):
        """
        若长时间完全无数据传输，可能无法自动超时
        """
        local = Path(local)
        local_size = local.stat().st_size
        remote_path = self._resolve_path(remote)

        try:
            self._transfer(
                total_size=local_size,
                desc=f"上传 {local.name}",
                timeout=timeout,
                action=lambda sftp, cb: sftp.put(str(local), remote_path, callback=cb),
                rollback=lambda sftp: sftp.remove(remote_path),
            )
        except TimeoutError as e:
            logger.error(f"上传超时: {e}")
            raise
        except Exception as e:
            logger.error(f"上传失败: {e}")
            raise

        logger.info(f"✅ 上传完成: {local} -> {remote_path}")

    def close(self):
        if self._ipc_slave:
            self._ipc_slave.close()
            self._ipc_slave = None
        self._manager.stop()
