"""CommandExecutor 命令执行引擎测试。

测试内容：
    - 成功执行命令（返回码 0）
    - 失败执行命令（返回码非 0）
    - 超时处理（kill 进程并抛出 ToolboxError）
    - execute_with_sudo 添加 sudo 前缀
    - 危险命令拦截
    - 安全命令放行
"""

import asyncio
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from backend.core.command_executor import CommandExecutor, CommandResult
from backend.core.exceptions import ToolboxError
from backend.core.logger import PluginLogger


# ============================================================
# Fixtures
# ============================================================

@pytest.fixture
def mock_logger():
    """Mock PluginLogger。"""
    logger = MagicMock(spec=PluginLogger)
    return logger


@pytest.fixture
def executor(mock_logger):
    """真实的 CommandExecutor 实例（logger 被 mock）。"""
    return CommandExecutor(mock_logger)


def _make_mock_proc(stdout=b'output', stderr=b'', returncode=0):
    """构造 mock 子进程对象。"""
    proc = MagicMock()
    proc.communicate = AsyncMock(return_value=(stdout, stderr))
    proc.returncode = returncode
    proc.kill = MagicMock()
    proc.wait = AsyncMock()
    return proc


# ============================================================
# 测试用例
# ============================================================


class TestExecuteSuccess:
    """测试命令成功执行。"""

    @pytest.mark.asyncio
    async def test_execute_success(self, executor, mock_logger):
        """返回码 0 时 success=True，stdout 正确解码。"""
        mock_proc = _make_mock_proc(
            stdout=b'hello world', stderr=b'', returncode=0
        )

        with patch(
            'asyncio.create_subprocess_shell',
            new_callable=AsyncMock,
            return_value=mock_proc,
        ):
            result = await executor.execute('echo hello')

        assert result.success is True
        assert result.stdout == 'hello world'
        assert result.stderr == ''
        assert result.return_code == 0


class TestExecuteFailure:
    """测试命令失败执行。"""

    @pytest.mark.asyncio
    async def test_execute_failure(self, executor, mock_logger):
        """返回码非 0 时 success=False，stderr 正确解码。"""
        mock_proc = _make_mock_proc(
            stdout=b'', stderr=b'command not found', returncode=127
        )

        with patch(
            'asyncio.create_subprocess_shell',
            new_callable=AsyncMock,
            return_value=mock_proc,
        ):
            result = await executor.execute('nonexistent_command')

        assert result.success is False
        assert result.stdout == ''
        assert result.stderr == 'command not found'
        assert result.return_code == 127


class TestExecuteTimeout:
    """测试命令超时处理。"""

    @pytest.mark.asyncio
    async def test_execute_timeout(self, executor, mock_logger):
        """超时后 kill 进程并抛出 ToolboxError(COMMAND_TIMEOUT)。"""
        mock_proc = _make_mock_proc()

        with patch(
            'asyncio.create_subprocess_shell',
            new_callable=AsyncMock,
            return_value=mock_proc,
        ):
            with patch(
                'asyncio.wait_for',
                new_callable=AsyncMock,
                side_effect=asyncio.TimeoutError,
            ):
                with pytest.raises(ToolboxError) as exc_info:
                    await executor.execute('sleep 100', timeout=1)

        assert exc_info.value.code == 'COMMAND_TIMEOUT'
        # 验证进程被 kill
        mock_proc.kill.assert_called_once()


class TestExecuteWithSudo:
    """测试 sudo 提权执行。"""

    @pytest.mark.asyncio
    async def test_execute_with_sudo(self, executor, mock_logger):
        """验证命令前添加了 'sudo ' 前缀。"""
        captured_command = []

        async def fake_execute(command, timeout=30, log_command=True):
            captured_command.append(command)
            return CommandResult(
                success=True, stdout='', stderr='', return_code=0
            )

        with patch.object(executor, 'execute', side_effect=fake_execute):
            await executor.execute_with_sudo('chpasswd', timeout=10)

        assert len(captured_command) == 1
        assert captured_command[0] == 'sudo chpasswd'


class TestValidateCommandBlocked:
    """测试危险命令拦截。"""

    @pytest.mark.parametrize(
        'dangerous_command',
        [
            'rm -rf /',
            'mkfs.ext4 /dev/sda1',
            'dd if=/dev/zero of=/dev/sda',
            'shutdown -h now',
            'reboot',
        ],
    )
    def test_validate_command_blocked(self, executor, dangerous_command):
        """危险命令被拦截并抛出 ToolboxError(COMMAND_FAILED)。"""
        with pytest.raises(ToolboxError) as exc_info:
            executor._validate_command(dangerous_command)

        assert exc_info.value.code == 'COMMAND_FAILED'


class TestValidateCommandSafe:
    """测试安全命令放行。"""

    @pytest.mark.parametrize(
        'safe_command',
        [
            'lscpu',
            'free -m',
            'df -h /',
            'systemctl is-active plugin_loader',
            'echo hello',
            'pgrep -x steam',
            'cat /proc/stat',
            'hostname',
            'uname -r',
            'rm -rf /home/deck/.local/share/Steam/config/htmlcache',
        ],
    )
    def test_validate_command_safe(self, executor, safe_command):
        """安全命令不被拦截，不抛出异常。"""
        # 不抛出异常即为通过
        executor._validate_command(safe_command)
