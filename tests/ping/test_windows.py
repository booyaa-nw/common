"""`common.ping.windows`の送信元指定(IcmpSendEcho2Ex)のテスト.

Windows上でのみ実行する。ループバック(127.0.0.1)のみを使い外部ネットワークに依存しない。
"""

from __future__ import annotations

import sys

import pytest

pytestmark = pytest.mark.skipif(sys.platform != "win32", reason="Windows専用")


def test_ping_with_src_ip_loopback():
    from common.ping import ping

    result = ping("127.0.0.1", timeout=1.0, src_ip="127.0.0.1")
    assert result.ok


def test_ping_with_src_ip_not_on_host_fails():
    from common.ping import ping

    # 192.0.2.0/24(TEST-NET-1)は自ホストに割り当てられていない前提
    result = ping("127.0.0.1", timeout=1.0, src_ip="192.0.2.123")
    assert not result.ok
    assert "IcmpSendEcho2Ex" in (result.message or "")


def test_ping_with_invalid_src_ip():
    from common.ping import ping

    result = ping("127.0.0.1", timeout=1.0, src_ip="not-an-ip")
    assert not result.ok
