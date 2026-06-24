"""DeckyInstaller Decky 安装模块测试。

测试内容：
    - 检测已安装（systemctl 返回 active）
    - 检测未安装（systemctl 返回非 active）
    - 已安装时安装返回 DECKY_ALREADY_INSTALLED
    - 安装成功
"""

from unittest.mock import AsyncMock, MagicMock

import pytest

from backend.core.command_executor import CommandResult
from backend.core.exceptions import ToolboxError
from backend.core.logger import PluginLogger
from backend.modules.decky_installer import DeckyInstaller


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
def installer(mock_executor, mock_logger):
    """使用 mock executor 的 DeckyInstaller。"""
    return DeckyInstaller(mock_executor, mock_logger)


# ============================================================
# check_installed 测试
# ============================================================


class TestCheckInstalledTrue:
    """测试检测已安装。"""

    @pytest.mark.asyncio
    async def test_check_installed_true(self, installer, mock_executor):
        """systemctl 返回 active，返回 {installed: True}。"""
        mock_executor.execute = AsyncMock(
            side_effect=[
                CommandResult(
                    success=True, stdout='active', stderr='',
                    return_code=0,
                ),  # systemctl is-active plugin_loader
                CommandResult(
                    success=True, stdout='2.12.1', stderr='',
                    return_code=0,
                ),  # cat version file
            ]
        )

        result = await installer.check_installed()

        assert result['installed'] is True
        assert 'version' in result
        assert result['version'] == '2.12.1'


class TestCheckInstalledFalse:
    """测试检测未安装。"""

    @pytest.mark.asyncio
    async def test_check_installed_false(self, installer, mock_executor):
        """systemctl 返回非 active，返回 {installed: False}。"""
        mock_executor.execute = AsyncMock(
            return_value=CommandResult(
                success=False, stdout='inactive', stderr='',
                return_code=3,
            )
        )

        result = await installer.check_installed()

        assert result['installed'] is False
        assert 'version' not in result


# ============================================================
# install 测试
# ============================================================


class TestInstallAlreadyInstalled:
    """测试已安装时安装。"""

    @pytest.mark.asyncio
    async def test_install_already_installed(
        self, installer, mock_executor
    ):
        """已安装时返回 DECKY_ALREADY_INSTALLED。"""
        mock_executor.execute = AsyncMock(
            side_effect=[
                CommandResult(
                    success=True, stdout='active', stderr='',
                    return_code=0,
                ),  # check_installed → systemctl is-active
                CommandResult(
                    success=True, stdout='2.12.1', stderr='',
                    return_code=0,
                ),  # _get_decky_version → cat version file
            ]
        )

        with pytest.raises(ToolboxError) as exc_info:
            await installer.install()

        assert exc_info.value.code == 'DECKY_ALREADY_INSTALLED'


class TestInstallSuccess:
    """测试安装成功。"""

    @pytest.mark.asyncio
    async def test_install_success(self, installer, mock_executor):
        """mock 安装脚本成功，返回 {success: True}。"""
        # check_installed 返回未安装
        mock_executor.execute = AsyncMock(
            return_value=CommandResult(
                success=False, stdout='inactive', stderr='',
                return_code=3,
            )
        )
        # 安装脚本成功
        mock_executor.execute_with_sudo = AsyncMock(
            return_value=CommandResult(
                success=True, stdout='', stderr='', return_code=0,
            )
        )

        result = await installer.install()

        assert result['success'] is True
        assert '安装' in result['message'] or '成功' in result['message']


class TestInstallNetworkError:
    """测试安装网络错误。"""

    @pytest.mark.asyncio
    async def test_install_network_error(self, installer, mock_executor):
        """网络错误时返回 NETWORK_ERROR。"""
        mock_executor.execute = AsyncMock(
            return_value=CommandResult(
                success=False, stdout='inactive', stderr='',
                return_code=3,
            )
        )
        # 安装脚本失败，stderr 包含 curl 错误
        mock_executor.execute_with_sudo = AsyncMock(
            return_value=CommandResult(
                success=False,
                stdout='',
                stderr='curl: (6) Could not resolve host',
                return_code=28,
            )
        )

        with pytest.raises(ToolboxError) as exc_info:
            await installer.install()

        assert exc_info.value.code == 'NETWORK_ERROR'
