"""SteamRepair Steam 修复模块测试。

测试内容：
    - 修复成功（Steam 未运行，清理缓存成功）
    - Steam 运行中返回 STEAM_RUNNING 错误
    - 缓存目录不存在仍返回成功
"""

from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from backend.core.command_executor import CommandResult
from backend.core.exceptions import ToolboxError
from backend.core.logger import PluginLogger
from backend.modules.steam_repair import HTMLCACHE_PATH, SteamRepair


# ============================================================
# Fixtures
# ============================================================

@pytest.fixture
def mock_logger():
    """Mock PluginLogger。"""
    return MagicMock(spec=PluginLogger)


@pytest.fixture
def mock_executor():
    """Mock CommandExecutor。"""
    executor = MagicMock()
    executor.execute = AsyncMock()
    executor.execute_with_sudo = AsyncMock()
    return executor


@pytest.fixture
def steam_repair(mock_executor, mock_logger):
    """使用 mock executor 的 SteamRepair。"""
    return SteamRepair(mock_executor, mock_logger)


# ============================================================
# 测试用例
# ============================================================


class TestRepairSuccess:
    """测试修复成功。"""

    @pytest.mark.asyncio
    async def test_repair_success(self, steam_repair, mock_executor):
        """Steam 未运行，清理缓存成功，返回 {success: True}。"""
        # pgrep 返回失败（Steam 未运行），rm -rf 返回成功
        mock_executor.execute = AsyncMock(
            side_effect=[
                CommandResult(
                    success=False, stdout='', stderr='not found',
                    return_code=1,
                ),  # pgrep -x steam（未找到进程）
                CommandResult(
                    success=True, stdout='', stderr='', return_code=0,
                ),  # rm -rf htmlcache
            ]
        )

        with patch(
            'backend.modules.steam_repair.os.path.exists',
            return_value=True,
        ):
            result = await steam_repair.repair()

        assert result['success'] is True
        assert '修复' in result['message'] or '重启' in result['message']


class TestRepairSteamRunning:
    """测试 Steam 运行中。"""

    @pytest.mark.asyncio
    async def test_repair_steam_running(self, steam_repair, mock_executor):
        """Steam 运行中，返回 STEAM_RUNNING 错误。"""
        # pgrep 返回成功（找到 Steam 进程）
        mock_executor.execute = AsyncMock(
            return_value=CommandResult(
                success=True, stdout='1234', stderr='', return_code=0,
            )
        )

        with pytest.raises(ToolboxError) as exc_info:
            await steam_repair.repair()

        assert exc_info.value.code == 'STEAM_RUNNING'


class TestRepairNoCache:
    """测试缓存目录不存在。"""

    @pytest.mark.asyncio
    async def test_repair_no_cache(self, steam_repair, mock_executor):
        """htmlcache 目录不存在，仍返回成功。"""
        # pgrep 返回失败（Steam 未运行）
        mock_executor.execute = AsyncMock(
            return_value=CommandResult(
                success=False, stdout='', stderr='not found',
                return_code=1,
            )
        )

        # htmlcache 目录不存在
        with patch(
            'backend.modules.steam_repair.os.path.exists',
            return_value=False,
        ):
            result = await steam_repair.repair()

        assert result['success'] is True
        # 验证只调用了一次 execute（pgrep），没有调用 rm
        assert mock_executor.execute.call_count == 1


class TestRepairCommandFailure:
    """测试清理缓存失败。"""

    @pytest.mark.asyncio
    async def test_repair_command_failure(self, steam_repair, mock_executor):
        """清理缓存失败，抛出 ToolboxError(COMMAND_FAILED)。"""
        mock_executor.execute = AsyncMock(
            side_effect=[
                CommandResult(
                    success=False, stdout='', stderr='not found',
                    return_code=1,
                ),  # pgrep（Steam 未运行）
                CommandResult(
                    success=False, stdout='', stderr='permission denied',
                    return_code=1,
                ),  # rm -rf（失败）
            ]
        )

        with patch(
            'backend.modules.steam_repair.os.path.exists',
            return_value=True,
        ):
            with pytest.raises(ToolboxError) as exc_info:
                await steam_repair.repair()

        assert exc_info.value.code == 'COMMAND_FAILED'
