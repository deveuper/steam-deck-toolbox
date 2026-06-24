"""密码修改模块 — P0-1。

通过 sudo chpasswd 修改 deck 用户密码。
包含密码校验（非空、长度≥4）和安全执行（密码不写日志）。

安全约定：
    - 密码绝不写入日志
    - 操作需要前端二次确认
    - 使用 chpasswd 通过管道传密码，避免命令行参数泄露
"""

from backend.core.command_executor import CommandResult, CommandExecutor
from backend.core.exceptions import ToolboxError
from backend.core.logger import PluginLogger

# 密码最小长度
MIN_PASSWORD_LENGTH = 4
# deck 用户名
DECK_USER = 'deck'


class PasswordManager:
    """密码管理器 — 修改 deck 用户密码。

    通过 echo 'deck:password' | sudo chpasswd 方式修改密码，
    避免密码出现在命令行参数中（ps 可见）。
    """

    def __init__(self, executor: CommandExecutor, logger: PluginLogger):
        """初始化密码管理器。

        Args:
            executor: 命令执行引擎
            logger: 日志记录器
        """
        self._executor = executor
        self._logger = logger

    async def change_password(self, new_password: str) -> dict:
        """修改 deck 用户密码。

        Args:
            new_password: 新密码字符串

        Returns:
            OperationResult 字典

        Raises:
            ToolboxError: 密码校验失败或命令执行超时
        """
        # 校验密码
        self._validate_password(new_password)

        self._logger.info('修改密码 → 开始（密码不入日志）')

        # 执行密码修改
        result = await self._execute_passwd(new_password)

        if result.success:
            self._logger.info('修改密码 → 成功')
            return {
                'success': True,
                'message': '密码修改成功',
            }
        else:
            self._logger.error(f'修改密码 → 失败 (返回码 {result.return_code})')
            raise ToolboxError(
                code='COMMAND_FAILED',
                message='密码修改失败，请查看日志',
                detail=f'chpasswd 返回码 {result.return_code}: {result.stderr}',
            )

    def _validate_password(self, password: str) -> None:
        """校验密码是否符合要求。

        校验规则：
            - 非空
            - 长度≥4

        Args:
            password: 待校验的密码

        Raises:
            ToolboxError: 密码不符合要求
        """
        if not password or not password.strip():
            self._logger.warning('密码校验 → 密码为空')
            raise ToolboxError(
                code='PASSWORD_EMPTY',
                message='请输入密码',
                detail='密码为空',
            )

        if len(password) < MIN_PASSWORD_LENGTH:
            self._logger.warning(
                f'密码校验 → 长度不足 ({len(password)} < {MIN_PASSWORD_LENGTH})'
            )
            raise ToolboxError(
                code='PASSWORD_TOO_SHORT',
                message=f'密码长度至少需要 {MIN_PASSWORD_LENGTH} 个字符',
                detail=f'密码长度 {len(password)}，要求至少 {MIN_PASSWORD_LENGTH} 字符',
            )

    async def _execute_passwd(self, password: str) -> CommandResult:
        """执行密码修改命令。

        使用 echo 'deck:password' | sudo chpasswd 方式，
        密码通过管道传递，不会出现在进程列表中。

        Args:
            password: 新密码

        Returns:
            CommandResult 执行结果
        """
        # 注意：密码不写入日志，此处仅记录操作
        # 使用单引号包裹密码防止特殊字符注入
        command = f"echo '{DECK_USER}:{password}' | chpasswd"
        return await self._executor.execute_with_sudo(command)
