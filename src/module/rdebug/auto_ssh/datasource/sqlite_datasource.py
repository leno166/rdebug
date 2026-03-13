"""
@文件: sqlite_datasource.py
@作者: 雷小鸥
@日期: 2026/3/12 14:54
@许可: MIT License
@描述: 
@版本: Version 1.0
"""
import sqlite3
from pathlib import Path
from ..utils import logger
from .schema import HostInfo, KeyLoginInfo, PasswordLoginInfo, AuthInfo, ConnectionInfo


class SqLiteDataSource:
    def __init__(self, db_path: Path):
        created = not db_path.exists()

        db_path.parent.mkdir(parents=True, exist_ok=True)

        # self.conn = sqlite3.connect(db_path, check_same_thread=False)
        self.conn = sqlite3.connect(db_path)
        self.conn.row_factory = sqlite3.Row

        self._init_schema()

        if created:
            logger.debug(f"Created {db_path}")

    def _init_schema(self):
        self.create_tables()
        self.create_view()

    def create_view(self):
        cur = self.conn.cursor()

        cur.execute("""
                    CREATE VIEW IF NOT EXISTS connection_view AS

                    SELECT hosts.id         AS host_id,
                           hosts.name       AS host_name,
                           hosts.ip,
                           hosts.port,
                           hosts.remark     AS host_remark,

                           'key'            AS method,

                           keys.username    AS username,
                           keys.private_key AS credential,
                           keys.passphrase,
                           keys.key_type,

                           keys.id          AS key_id,
                           NULL             AS password_id

                    FROM hosts
                             JOIN keys


                    UNION ALL


                    SELECT hosts.id           AS host_id,
                           hosts.name         AS host_name,
                           hosts.ip,
                           hosts.port,
                           hosts.remark       AS host_remark,

                           'password'         AS method,

                           passwords.username AS username,
                           passwords.password AS credential,
                           NULL,
                           NULL,

                           NULL               AS key_id,
                           passwords.id       AS password_id

                    FROM hosts
                             JOIN passwords
                    """)

        self.conn.commit()

    def create_tables(self):
        cur = self.conn.cursor()

        cur.execute("""
                    CREATE TABLE IF NOT EXISTS hosts
                    (
                        id     INTEGER PRIMARY KEY,
                        name   TEXT,
                        ip     TEXT,
                        port   INTEGER,
                        remark TEXT
                    )
                    """)

        cur.execute("""
                    CREATE TABLE IF NOT EXISTS keys
                    (
                        id          INTEGER PRIMARY KEY,
                        username    TEXT,
                        private_key TEXT,
                        passphrase  TEXT,
                        key_type    TEXT,
                        remark      TEXT
                    )
                    """)

        cur.execute("""
                    CREATE TABLE IF NOT EXISTS passwords
                    (
                        id       INTEGER PRIMARY KEY,
                        username TEXT,
                        password TEXT,
                        remark   TEXT
                    )
                    """)

        cur.execute("""
                    CREATE TABLE IF NOT EXISTS auth
                    (
                        id      INTEGER PRIMARY KEY AUTOINCREMENT,
                        host_id INTEGER,
                        method  TEXT,
                        auth_id INTEGER
                    )
                    """)

        self.conn.commit()

    # noinspection SqlWithoutWhere
    def reset_tables(self):
        cur = self.conn.cursor()

        cur.execute("DELETE FROM hosts")
        cur.execute("DELETE FROM keys")
        cur.execute("DELETE FROM passwords")

        self.conn.commit()

    def insert_hosts(self, hosts):
        cur = self.conn.cursor()

        for host in hosts:
            if isinstance(host, HostInfo):
                host = host.model_dump()

            cur.execute(
                """
            INSERT OR REPLACE INTO hosts
            (id, name, ip, port, remark)
            VALUES (:id, :name, :ip, :port, :remark)
            """, host
            )

        self.conn.commit()

    def insert_keys(self, keys):
        cur = self.conn.cursor()

        for key in keys:
            if isinstance(key, KeyLoginInfo):
                key = key.model_dump()

            cur.execute(
                """
            INSERT OR REPLACE INTO keys
            (id, username, private_key, passphrase, key_type, remark)
            VALUES (:id, :username, :private_key, :passphrase, :key_type, :remark)
            """, key
            )

        self.conn.commit()

    def insert_passwords(self, passwords):
        cur = self.conn.cursor()

        for password in passwords:
            if isinstance(password, PasswordLoginInfo):
                password = password.model_dump()

            cur.execute(
                """
            INSERT OR REPLACE INTO passwords
            (id, username, password, remark)
            VALUES (:id, :username, :password, :remark)
            """, password

            )

        self.conn.commit()

    def save_auth(self, auth_info: AuthInfo):

        cur = self.conn.cursor()

        if isinstance(auth_info, AuthInfo):
            auth_info = auth_info.model_dump()

        cur.execute(
            "INSERT INTO auth (host_id, method, auth_id) VALUES (:host_id, :method, :auth_id)",
            auth_info
        )

        self.conn.commit()

    @staticmethod
    def _build_where(**filters):
        if not filters:
            return "", []

        cond = []
        values = []

        for key, value in filters.items():
            cond.append(f"{key}=?")
            values.append(value)

        return "WHERE " + " AND ".join(cond), values

    def get_auth(self, index):
        if index >= 0:
            raise ValueError("index 必须是负数，例如 -1 表示最近一次")

        cur = self.conn.cursor()

        offset = -index - 1

        cur.execute(
            "SELECT * FROM auth ORDER BY id DESC LIMIT 1 OFFSET ?",
            (offset,)
        )

        row = cur.fetchone()

        auth_info = AuthInfo(**dict(row)) if row else None

        host_id = auth_info.host_id
        method = auth_info.method
        auth_id = auth_info.auth_id

        # 精确查 hosts
        cur.execute(
            "SELECT * FROM hosts WHERE id=?",
            (host_id,)
        )

        host_row = cur.fetchone()
        if not host_row:
            return None

        host = HostInfo(**dict(host_row)) if host_row else None

        if method == 'key':
            cur.execute(
                "SELECT * FROM keys WHERE id=?",
                (auth_id,)
            )

            cred_row = cur.fetchone()
            if not cred_row:
                return None

            cred = KeyLoginInfo(**dict(cred_row)) if cred_row else None

        elif method == "password":
            cur.execute(
                "SELECT * FROM passwords WHERE id=?",
                (auth_id,)
            )

            cred_row = cur.fetchone()
            if not cred_row:
                return None

            cred = PasswordLoginInfo(**dict(cred_row)) if cred_row else None

        else:
            raise ValueError(f"未知认证类型: {method}")

        return ConnectionInfo(host=host, method=method, credential=cred)

    def get_connections(self, **filters):
        where, values = self._build_where(**filters)

        cur = self.conn.cursor()

        cur.execute(
            f"SELECT * FROM connection_view {where}",
            values
        )

        rows = cur.fetchall()

        result = []

        for r in rows:
            row = dict(r)

            # noinspection PyTypeChecker
            host = HostInfo(
                id=row["host_id"],
                name=row["host_name"],
                ip=row["ip"],
                port=row["port"],
                remark=row["host_remark"],
            )

            if row["method"] == "key":
                # noinspection PyTypeChecker
                key = KeyLoginInfo(
                    id=row["key_id"],
                    username=row["username"],
                    private_key=row["credential"],
                    passphrase=row["passphrase"],
                    key_type=row["key_type"],
                    remark=''
                )

                conn = ConnectionInfo(
                    host=host,
                    method="key",
                    credential=key
                )
                result.append(conn)

            elif row["method"] == "password":

                # noinspection PyTypeChecker
                password = PasswordLoginInfo(
                    id=row["password_id"],
                    username=row["username"],
                    password=row["credential"],
                    remark=None
                )

                conn = ConnectionInfo(
                    host=host,
                    method="password",
                    credential=password
                )
                result.append(conn)

            else:
                raise ValueError(f"未知认证类型: {row['method']}")

        result.sort(key=lambda c: c.method != "key")
        return result
