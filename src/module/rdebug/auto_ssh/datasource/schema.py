"""
@文件: schema.py
@作者: 雷小鸥
@日期: 2026/3/12 14:54
@许可: MIT License
@描述: 
@版本: Version 1.0
"""
from pydantic import BaseModel, field_validator
from typing import Literal
import ipaddress
from pathlib import Path


class HostInfo(BaseModel):
    id: int = None
    name: str = ''
    ip: str
    port: int = 22
    remark: str = ''

    @field_validator('ip')
    def validator_ip(cls, value):
        try:
            ipaddress.IPv4Address(value)
        except ValueError:
            raise ValueError("ip 必须是合法 IPv4/IPv6 地址")
        return value

    @field_validator("port")
    def validate_port(cls, v):
        if not (1 <= v <= 65535):
            raise ValueError("port 必须在 1-65535")
        return v


class KeyLoginInfo(BaseModel):
    id: int = None
    username: str
    private_key: str
    passphrase: str
    key_type: str
    remark: str = ''

    @field_validator("username")
    def validate_username(cls, v):
        if not v:
            raise ValueError("username 不能为空")
        return v

    @field_validator("private_key", mode='before')
    def validate_private_key_before(cls, v):
        p = Path(v)
        if p.exists() and p.is_file():
            v = p.read_text()

        return v

    @field_validator("private_key")
    def validate_private_key(cls, v):
        if "BEGIN" not in v:
            raise ValueError("private_key 看起来不是合法私钥")
        return v


class PasswordLoginInfo(BaseModel):
    id: int = None
    username: str
    password: str
    remark: str = ''

    @field_validator("username")
    def validate_username(cls, v):
        if not v:
            raise ValueError("username 不能为空")
        return v

    @field_validator("password")
    def validate_password(cls, v):
        if not v:
            raise ValueError("password 不能为空")
        return v


class AuthInfo(BaseModel):
    id: int = None
    host_id: int
    method: Literal["key", "password"]
    auth_id: int


class ConnectionInfo(BaseModel):
    host: HostInfo
    method: Literal["key", "password"]
    credential: KeyLoginInfo | PasswordLoginInfo
