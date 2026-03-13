"""
@文件: build.py
@作者: 雷小鸥
@日期: 2026/3/13 17:17
@许可: MIT License
@描述:
    Nuitka 构建脚本  用于统一管理编译参数

    使用方式：
        python build.py

@版本: Version 1.0
"""
import subprocess
import sys

# ===============================
# 基础配置
# ===============================

# 入口脚本
ENTRY_SCRIPT = "main.py"

# 输出目录
OUTPUT_DIR = "release"

# ===============================
# Nuitka 编译参数
# ===============================

NUITKA_OPTIONS = [

    # ---------- 输出 ----------
    "--onefile",  # 打包成单文件 exe
    f"--output-dir={OUTPUT_DIR}",  # 输出目录
    '--output-filename=rdebug.exe',  # 输出名
    "--remove-output",  # 编译前自动清理旧 build

    '--standalone',

    # ---------- 依赖处理 ----------
    "--follow-imports",  # 自动包含所有 import 的模块
    "--include-package=cryptography",
    "--include-package=paramiko",

    # ---------- 编译优化 ----------
    "--lto=yes",  # 链接时优化（减小体积 + 提升性能）
    "--clang",  # 使用 clang 编译器（代码质量更好）

    # ---------- 构建体验 ----------
    "--assume-yes-for-downloads",  # 自动下载 zig / clang 等依赖
    "--show-progress",  # 显示编译进度

    # ---------- 裁剪无用模块 ----------
    "--nofollow-import-to=tkinter",  # CLI 工具通常不需要 GUI
    "--nofollow-import-to=test",  # 删除 Python 测试模块
    "--nofollow-import-to=pydoc",  # 删除文档模块

    # ---------- Windows 特定 ----------
    "--windows-console-mode=force",  # CLI 程序强制控制台模式

    # '--windows-icon-from-ico=',  # 你的.ico 软件的图标
    '--windows-company-name="Leno Augenstern"',  # Windows下软件公司信息
    '--windows-product-name=rdebug',  # Windows下软件名称
    '--windows-file-version=1.0.0.0',  # Windows下软件的信息
    '--windows-product-version=1.0.0.0',  # Windows下软件的产品信息
    '--windows-file-description="Remote Debug Tool"',  # Windows下软件的作用描述

]


# ===============================
# 构建函数
# ===============================

def build():
    """
    调用 Nuitka 编译项目
    """

    cmd = [
        sys.executable,
        "-m",
        "nuitka",
        ENTRY_SCRIPT,
        *NUITKA_OPTIONS
    ]

    print("执行构建命令：")
    print(" ".join(cmd))
    print()

    subprocess.run(cmd, check=True)


# ===============================
# 程序入口
# ===============================

if __name__ == "__main__":
    build()
