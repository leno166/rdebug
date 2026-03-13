"""
@文件: logger.py
@作者: 雷小鸥
@日期: 2025/12/9 11:09
@许可: MIT License
@描述: 
@版本: Version 1.0
"""
import logging
import re
import sys
from pathlib import Path
from datetime import datetime, timedelta

LOG_NAME = "rdebug"

# 定义时间格式字符串
LOG_TIMESTAMP_FORMAT = '%Y年%m月%d日 %H时%M分%S秒'
# 生成当前时间戳字符串
LOG_TIMESTAMP_STR = datetime.now().strftime(LOG_TIMESTAMP_FORMAT)

logger = logging.getLogger(LOG_NAME)

# ================= 配置区域 =================
# ⚠️ 截止日期设置  格式：YYYY-MM-DD
EXPIRATION_DATE_STR = "2026-06-15"
EXPIRATION_DATE = datetime.strptime(EXPIRATION_DATE_STR, "%Y-%m-%d").date()


# ===========================================

def check_expiration():
    """
    检查当前日期是否超过授权截止日期。
    如果过期，打印错误信息并终止程序。
    """
    today = datetime.now().date()

    if today > EXPIRATION_DATE:
        error_msg = f"""
╔══════════════════════════════════════════════════════════╗
║  ⛔ 系统已停止服务 (System Expired)                       ║
╠══════════════════════════════════════════════════════════╣
║  当前日期：{today}                                        ║
║  截止日期：{EXPIRATION_DATE}                              ║
║                                                          ║
║  您的授权/试用期已于 {EXPIRATION_DATE_STR} 结束。           ║
║  请联系管理员更新版本或获取新的授权码。                     ║
╚══════════════════════════════════════════════════════════╝
        """
        # 尝试记录到标准输出（因为 logger 可能还没完全初始化）
        print(error_msg)

        # 如果 logger 已经部分可用，也可以尝试记录一条 critical 日志
        if logger.handlers:
            logger.critical("System expired. Terminating.")

        # 强制退出程序，返回码 1 表示异常退出
        sys.exit(1)

    # 可选：在到期前 N 天发出警告 (例如提前 7 天)
    warning_threshold = EXPIRATION_DATE - timedelta(days=7)
    if today >= warning_threshold and today <= EXPIRATION_DATE:
        days_left = (EXPIRATION_DATE - today).days
        warning_msg = f"⚠️  警告：系统将在 {days_left} 天后过期 ({EXPIRATION_DATE})，请尽快联系管理员！"
        print(warning_msg)
        # 注意：此时 logger 可能还没 addHandler，所以先 print，等 setup_logger 完成后会自动记录


def is_old(path: Path, days=1) -> bool:
    """
    判断日志文件是否过期
    """
    # 构造正则表达式匹配文件名中的日期部分
    # 假设文件名格式固定为: "app 2023年01月01日 ..."
    pattern = rf'^{re.escape(LOG_NAME)}\s+(\d{{4}}年\d{{2}}月\d{{2}}日)'
    match = re.search(pattern, path.name)

    if not match:
        return False

    file_date_str = match.group(1)

    try:
        # 【核心修复】使用 strptime 将字符串解析为 datetime 对象
        # 原代码错误地使用了 strftime
        parsed_dt = datetime.strptime(file_date_str, "%Y年%m月%d日")
        file_date = parsed_dt.date()

        cutoff_date = datetime.now().date() - timedelta(days=days)
        return file_date < cutoff_date
    except ValueError:
        # 如果日期格式不合法（例如 2023年13月01日），视为不过期或不处理
        return False


def cleanup_old_logs(log_dir: Path, current_log: Path, days=1):
    """
    清理旧日志
    """

    for log_file in log_dir.glob(f"{LOG_NAME} *.log"):

        if log_file == current_log:
            continue

        if is_old(log_file, days):

            try:
                log_file.unlink()
                print(f"Deleted old log file: {log_file}")

            except Exception as e:
                print(f"Failed to delete {log_file}: {e}")


def setup_logger(root_path: Path | str):
    """
    初始化日志系统

    root_path 作为程序根目录
    """

    if logger.handlers:
        return logger

    log_dir = Path(root_path) / "logs"

    log_dir.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now().strftime(LOG_TIMESTAMP_FORMAT)

    log_file = log_dir / f"{LOG_NAME} {timestamp}.log"

    logger.setLevel(logging.DEBUG)

    cleanup_old_logs(log_dir, log_file, days=30)

    formatter = logging.Formatter(
        "%(asctime)s | %(levelname)s | %(filename)s:%(lineno)4d - %(funcName)s() ->| %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    file_handler = logging.FileHandler(log_file, mode="w", encoding="utf-8")
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(formatter)

    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.ERROR)
    console_handler.setFormatter(formatter)

    logger.addHandler(file_handler)
    logger.addHandler(console_handler)

    logger.info(f"Logger initialized. Writing to: {log_file}")

    return logger


check_expiration()
