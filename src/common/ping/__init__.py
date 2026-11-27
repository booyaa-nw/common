"""OS判定によるping実装のディスパッチ.

`tools/mping` で自己完結モジュールとして実装・pytest済みの上で本モジュール
(`common.ping`)へ移植したもの(移植元: `mping/ping/__init__.py`)。
"""

from __future__ import annotations

import asyncio
import sys

from common.ping.base import PingResult

__all__ = ["ping", "ping_async", "PingResult"]


async def ping_async(
    dst_ip: str,
    *,
    ttl: int,
    timeout: float,
    data_size: int,
    df: bool,
    src_ip: str | None = None,
) -> PingResult:
    """OSに応じたping実装を非同期に実行する.

    `src_ip` を指定すると送信元アドレスを固定する(Windows: IcmpSendEcho2Ex、Linux: bind)。

    Windows: ブロッキングする ctypes 呼び出しを `asyncio.to_thread` でオフロード。
    Linux: `icmplib` のネイティブ非同期APIを利用予定(現時点では未実装)。
    """
    if sys.platform == "win32":
        from common.ping.windows import WindowsPingConfig, ping_once

        config = WindowsPingConfig(
            ttl=ttl, timeout_ms=int(timeout * 1000), data_size=data_size, df=df, src_ip=src_ip
        )
        return await asyncio.to_thread(ping_once, dst_ip, config)

    from common.ping.linux import LinuxPingConfig, ping_once_async

    linux_config = LinuxPingConfig(ttl=ttl, timeout=timeout, data_size=data_size, df=df, src_ip=src_ip)
    return await ping_once_async(dst_ip, linux_config)


def ping(
    dst_ip: str,
    *,
    ttl: int = 64,
    timeout: float = 1.0,
    data_size: int = 32,
    df: bool = False,
    src_ip: str | None = None,
) -> PingResult:
    """1回の ICMP echo を同期実行する(イベントループを使わない呼び出し元向け)."""
    if sys.platform == "win32":
        from common.ping.windows import WindowsPingConfig, ping_once

        return ping_once(
            dst_ip,
            WindowsPingConfig(ttl=ttl, timeout_ms=int(timeout * 1000), data_size=data_size, df=df, src_ip=src_ip),
        )

    from common.ping.linux import LinuxPingConfig
    from common.ping.linux import ping_once as linux_ping_once

    return linux_ping_once(
        dst_ip, LinuxPingConfig(ttl=ttl, timeout=timeout, data_size=data_size, df=df, src_ip=src_ip)
    )
