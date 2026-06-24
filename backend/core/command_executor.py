"""统一命令执行引擎 — 异步执行系统命令。

封装 asyncio.subprocess，提供 execute() 和 execute_with_sudo() 方法，
统一处理超时、错误捕获和日志记录。所有功能模块通过此引擎执行系统命令。

使用示例:
    executor = CommandExecutor(logger)
    result = await executor.execute("lscpu")
    if result.success:
        print(result.stdout)
"""

import asyncio
import re
from dataclasses import dataclass

from backend.core.exceptions import ToolboxError
from backend.core.logger import PluginLogger


@dataclass
class CommandResult:
    """命令执行结果。

    Attributes:
        success: 命令是否执行成功（return_code == 0）
        stdout: 标准输出内容
        stderr: 标准错误内容
        return_code: 进程返回码
    """

    success: bool
    stdout: str
    stderr: str
    return_code: int

    def to_dict(self) -> dict:
        """转换为字典格式。

        Returns:
            包含 success/stdout/stderr/return_code 的字典
        """
        return {
            'success': self.success,
            'stdout': self.stdout,
            'stderr': self.stderr,
            'return_code': self.return_code,
        }


class CommandExecutor:
    """统一命令执行引擎。

    通过 asyncio.subprocess 异步执行系统命令，支持超时控制和
    sudo 提权（Steam Deck 默认 deck 用户免密 sudo）。
    """

    # 禁止执行的危险命令（使用正则精确匹配，避免误拦截合法路径）
    # rm -rf / 仅匹配根目录删除，rm -rf /home/... 等合法路径不受影响
    _BLOCKED_PATTERNS: tuple[re.Pattern[str], ...] = (
        re.compile(r'rm\s+-rf\s+/($|\s)'),  # rm -rf / 或 rm -rf / 后跟空格
        re.compile(r'rm\s+-rf\s+/\*'),  # rm -rf /* 删除根目录下所有内容
        re.compile(r'mkfs'),  # 格式化文件系统
        re.compile(r'dd\s+if='),  # dd 写入磁盘
        re.compile(r'shutdown'),  # 关机
        re.compile(r'reboot'),  # 重启
    )

    def __init__(self, logger: PluginLogger):
        """初始化命令执行引擎。

        Args:
            logger: 日志记录器
        """
        self._logger = logger

    async def execute(
        self, command: str, timeout: int = 30, log_command: bool = True
    ) -> CommandResult:
        """异步执行系统命令（普通用户权限）。

        Args:
            command: 要执行的命令字符串
            timeout: 超时时间（秒），默认 30 秒
            log_command: 是否将完整命令写入日志。对于含敏感信息
                （如密码）的命令，应传 False 防止泄露。默认 True。

        Returns:
            CommandResult 对象，包含执行结果

        Raises:
            ToolboxError: 命令被禁止或执行超时
        """
        self._validate_command(command)

        if log_command:
            self._logger.debug(f'执行命令: {command}')

        try:
            proc = await asyncio.create_subprocess_shell(
                command,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
            )
        except Exception as e:
            self._logger.error(f'启动进程失败: {e}')
            return CommandResult(
                success=False,
                stdout='',
                stderr=str(e),
                return_code=-1,
            )

        try:
            stdout_bytes, stderr_bytes = await asyncio.wait_for(
                proc.communicate(), timeout=timeout
            )
        except asyncio.TimeoutError:
            proc.kill()
            await proc.wait()
            if log_command:
                self._logger.error(f'命令超时 ({timeout}s): {command}')
            else:
                self._logger.error(f'命令超时 ({timeout}s)')
            raise ToolboxError(
                code='COMMAND_TIMEOUT',
                message='操作超时，请重试',
                detail=(
                    f'命令执行超过 {timeout} 秒: {command}'
                    if log_command
                    else f'命令执行超过 {timeout} 秒'
                ),
            )

        stdout = stdout_bytes.decode('utf-8', errors='replace').strip()
        stderr = stderr_bytes.decode('utf-8', errors='replace').strip()
        return_code = proc.returncode if proc.returncode is not None else -1
        success = return_code == 0

        if success:
            self._logger.debug(f'命令执行成功 (返回码 {return_code})')
        else:
            self._logger.warning(
                f'命令执行失败 (返回码 {return_code}): {stderr[:200]}'
            )

        return CommandResult(
            success=success,
            stdout=stdout,
            stderr=stderr,
            return_code=return_code,
        )

    async def execute_with_sudo(
        self, command: str, timeout: int = 30
    ) -> CommandResult:
        """异步执行需要提权的系统命令（通过 sudo）。

        Steam Deck 默认配置下 deck 用户拥有免密 sudo 权限。
        在命令前添加 'sudo' 前缀实现提权。

        Args:
            command: 要执行的命令字符串（不含 sudo 前缀）
            timeout: 超时时间（秒），默认 30 秒

        Returns:
            CommandResult 对象

        Raises:
            ToolboxError: 命令超时
        """
        sudo_command = f'sudo {command}'
        self._logger.debug('执行提权命令（密码不入日志）')
        # 传 log_command=False 防止含敏感信息的命令被写入日志
        return await self.execute(sudo_command, timeout, log_command=False)

    def _validate_command(self, command: str) -> None:
        """校验命令安全性，阻止危险命令。

        使用正则表达式精确匹配危险命令，避免误拦截合法路径。
        例如 `rm -rf /` 被拦截，但 `rm -rf /home/deck/...` 不受影响。

        Args:
            command: 待校验的命令字符串

        Raises:
            ToolboxError: 命令包含危险操作
        """
        for pattern in self._BLOCKED_PATTERNS:
            if pattern.search(command):
                self._logger.error(f'检测到危险命令被阻止: {pattern.pattern}')
                raise ToolboxError(
                    code='COMMAND_FAILED',
                    message='操作失败，该命令被安全策略阻止',
                    detail=f'危险命令被阻止: {pattern.pattern}',
                )
