"""pytest 配置和公共 fixtures。

在测试收集前注入 decky mock 模块，并提供通用 fixtures。
"""

import sys
from unittest.mock import AsyncMock, MagicMock

import pytest

# ============================================================
# 在任何 import 之前注入 decky mock 模块
# decky 模块仅在 SteamOS / Decky Loader 运行时环境中存在，
# 本地测试需要 mock 它以避免 ImportError。
# ============================================================
if 'decky' not in sys.modules:
    decky_mock = MagicMock()
    decky_mock.logger = MagicMock()
    decky_mock.plugin = MagicMock()
    sys.modules['decky'] = decky_mock


# ============================================================
# Fixtures
# ============================================================

@pytest.fixture
def mock_decky_logger():
    """提供 mock 的 Decky logger 对象。"""
    logger = MagicMock()
    logger.info = MagicMock()
    logger.error = MagicMock()
    logger.warning = MagicMock()
    logger.debug = MagicMock()
    return logger


@pytest.fixture
def mock_logger():
    """提供 mock 的 PluginLogger 实例。"""
    logger = MagicMock()
    logger.info = MagicMock()
    logger.error = MagicMock()
    logger.warning = MagicMock()
    logger.debug = MagicMock()
    return logger


@pytest.fixture
def mock_executor():
    """提供 mock 的 CommandExecutor 实例。

    默认 execute 和 execute_with_sudo 返回失败的 CommandResult，
    各测试可按需覆盖返回值。
    """
    from backend.core.command_executor import CommandResult

    executor = MagicMock()
    executor.execute = AsyncMock(
        return_value=CommandResult(
            success=False, stdout='', stderr='mock error', return_code=1
        )
    )
    executor.execute_with_sudo = AsyncMock(
        return_value=CommandResult(
            success=False, stdout='', stderr='mock error', return_code=1
        )
    )
    return executor


@pytest.fixture
def command_result_factory():
    """提供 CommandResult 工厂函数，便于测试中构造结果对象。"""
    from backend.core.command_executor import CommandResult

    def _create(success=True, stdout='', stderr='', return_code=0):
        return CommandResult(
            success=success,
            stdout=stdout,
            stderr=stderr,
            return_code=return_code,
        )

    return _create
