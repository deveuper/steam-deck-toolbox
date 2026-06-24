"""PasswordManager 密码修改模块测试。

测试内容：
    - 修改密码成功
    - 密码为空校验
    - 密码过短校验
    - 密码合法校验
    - 命令执行失败
    - 密码不入日志（安全测试）
"""

import asyncio
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from backend.core.command_executor import CommandExecutor, CommandResult
from backend.core.exceptions import ToolboxError
from backend.core.logger import PluginLogger
from backend.modules.password_manager import (
    DECK_USER,
    MIN_PASSWORD_LENGTH,
    PasswordManager,
)


# ============================================================
# Fixtures
# ============================================================

@pytest.fixture
def mock_logger():
    """Mock PluginLogger。"""
    logger = MagicMock(spec=PluginLogger)
    return logger


@pytest.fixture
def mock_executor():
    """Mock CommandExecutor。"""
    executor = MagicMock()
    executor.execute = AsyncMock()
    executor.execute_with_sudo = AsyncMock()
    return executor


@pytest.fixture
def password_manager(mock_executor, mock_logger):
    """使用 mock executor 的 PasswordManager。"""
    return PasswordManager(mock_executor, mock_logger)


# ============================================================
# 测试用例
# ============================================================


class TestChangePasswordSuccess:
    """测试密码修改成功。"""

    @pytest.mark.asyncio
    async def test_change_password_success(self, password_manager, mock_executor):
        """mock executor 返回成功，验证返回 {success: True}。"""
        mock_executor.execute_with_sudo = AsyncMock(
            return_value=CommandResult(
                success=True, stdout='', stderr='', return_code=0
            )
        )

        result = await password_manager.change_password('NewPass123')

        assert result['success'] is True
        assert '成功' in result['message']
        # 验证 execute_with_sudo 被调用
        mock_executor.execute_with_sudo.assert_called_once()


class TestValidatePasswordEmpty:
    """测试空密码校验。"""

    @pytest.mark.asyncio
    async def test_validate_password_empty(self, password_manager):
        """空密码抛出 ToolboxError(PASSWORD_EMPTY)。"""
        with pytest.raises(ToolboxError) as exc_info:
            await password_manager.change_password('')

        assert exc_info.value.code == 'PASSWORD_EMPTY'

    @pytest.mark.asyncio
    async def test_validate_password_whitespace(self, password_manager):
        """纯空白密码也抛出 PASSWORD_EMPTY。"""
        with pytest.raises(ToolboxError) as exc_info:
            await password_manager.change_password('   ')

        assert exc_info.value.code == 'PASSWORD_EMPTY'


class TestValidatePasswordTooShort:
    """测试密码过短校验。"""

    @pytest.mark.asyncio
    async def test_validate_password_too_short(self, password_manager):
        """3 字符密码抛出 ToolboxError(PASSWORD_TOO_SHORT)。"""
        with pytest.raises(ToolboxError) as exc_info:
            await password_manager.change_password('abc')

        assert exc_info.value.code == 'PASSWORD_TOO_SHORT'


class TestValidatePasswordValid:
    """测试合法密码校验。"""

    @pytest.mark.asyncio
    async def test_validate_password_valid_4chars(
        self, password_manager, mock_executor
    ):
        """4 字符密码校验通过，不抛出异常。"""
        mock_executor.execute_with_sudo = AsyncMock(
            return_value=CommandResult(
                success=True, stdout='', stderr='', return_code=0
            )
        )

        # 不抛出异常即为通过
        result = await password_manager.change_password('abcd')

        assert result['success'] is True

    @pytest.mark.asyncio
    async def test_validate_password_valid_long(
        self, password_manager, mock_executor
    ):
        """长密码校验通过。"""
        mock_executor.execute_with_sudo = AsyncMock(
            return_value=CommandResult(
                success=True, stdout='', stderr='', return_code=0
            )
        )

        result = await password_manager.change_password('VeryLongPassword!123')

        assert result['success'] is True


class TestChangePasswordCommandFailure:
    """测试命令执行失败。"""

    @pytest.mark.asyncio
    async def test_change_password_command_failure(
        self, password_manager, mock_executor
    ):
        """mock executor 返回失败，验证抛出 ToolboxError(COMMAND_FAILED)。"""
        mock_executor.execute_with_sudo = AsyncMock(
            return_value=CommandResult(
                success=False,
                stdout='',
                stderr='chpasswd failed',
                return_code=1,
            )
        )

        with pytest.raises(ToolboxError) as exc_info:
            await password_manager.change_password('ValidPass123')

        assert exc_info.value.code == 'COMMAND_FAILED'


class TestPasswordNotInLog:
    """安全测试：密码明文不应出现在任何日志中。"""

    @pytest.mark.asyncio
    async def test_password_not_in_log(self, mock_logger):
        """验证日志中不包含密码明文。

        使用真实的 CommandExecutor（仅 mock 子进程），
        验证 execute 方法不会将包含密码的命令写入日志。
        """
        test_password = 'MySecretPassword123!'

        # 使用真实 executor（logger 被 mock 以捕获日志调用）
        real_executor = CommandExecutor(mock_logger)
        pm = PasswordManager(real_executor, mock_logger)

        # Mock 子进程
        mock_proc = MagicMock()
        mock_proc.communicate = AsyncMock(return_value=(b'', b''))
        mock_proc.returncode = 0

        with patch(
            'asyncio.create_subprocess_shell',
            new_callable=AsyncMock,
            return_value=mock_proc,
        ):
            await pm.change_password(test_password)

        # 检查所有日志调用是否包含密码明文
        log_methods = [
            mock_logger.debug,
            mock_logger.info,
            mock_logger.warning,
            mock_logger.error,
        ]

        for log_method in log_methods:
            for call in log_method.call_args_list:
                for arg in call.args:
                    assert test_password not in str(arg), (
                        f'密码明文出现在日志中: {arg}'
                    )
                for kwarg in call.kwargs.values():
                    assert test_password not in str(kwarg), (
                        f'密码明文出现在日志中: {kwarg}'
                    )
