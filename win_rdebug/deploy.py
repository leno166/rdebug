"""
@文件: win_rdebug.script
@作者: 雷小鸥
@日期: 2026/3/10 09:22
@许可: MIT License
@描述: 
@版本: Version 1.0
"""
from __future__ import annotations
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from interface import session

from pathlib import Path

with session:
    session >> 'cd /'

    session >> 'mount, chmod'

    session.upload('', '')

    session >> 'sync'

    session('cd /')

    session >> 'cd /'

    session << 'cd /'

    for line in session @ 'tail -f /syslog':
        print(line)





    session.easy_cmd('cd /')

    session.easy_cmd('ls')

    session.easy_cmd('cd var')

    session.easy_cmd('ls')

    session.easy_cmd('cd log')

    session.easy_cmd('ls | grep sys')

    session.download(Path('./syslog'), 'syslog')

    # session.download(Path(__file__).parent / 'logs.tar.gz', '/opt/other/logs.tar.gz')

session.close()
