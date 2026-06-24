"""Steam 商店修复模块 — P0-4。

清理 Steam HTML 缓存，修复商店页面加载异常。

修复方式：
    删除 ~/.local/share/Steam/config/htmlcache/ 目录下的缓存文件。

安全说明：
    - 仅清理缓存，不修改 Steam 配置
    - 需要用户关闭 Steam 后操作
    - 操作前检查 Steam 进程是否运行
"""

import os

from backend.core.command_executor import CommandResult, CommandExecutor
from backend.core.exceptions import ToolboxError
from backend.core.logger import PluginLogger

# Steam htmlcache 目录路径
HTMLCACHE_PATH = os.path.expanduser(
    '~/.local/share/Steam/config/htmlcache'
)

# Steam 进程名
STEAM_PROCESS = 'steam'


class SteamRepair:
    """Steam 商店修复器。

    通过清理 Steam HTML 缓存修复商店页面加载异常。
    """

    def __init__(self, executor: CommandExecutor, logger: PluginLogger):
        """初始化 Steam 修复器。

        Args:
            executor: 命令执行引擎
            logger: 日志记录器
        """
        self._executor = executor
        self._logger = logger

    async def repair(self) -> dict:
        """执行 Steam 商店修复。

        流程：
            1. 检查 Steam 进程是否运行（运行中则提示先关闭）
            2. 清理 htmlcache 缓存目录

        Returns:
            OperationResult 字典

        Raises:
            ToolboxError: Steam 正在运行或清理失败
        """
        self._logger.info('Steam 商店修复 → 开始')

        # 检查 Steam 进程是否运行
        if await self._is_steam_running():
            self._logger.warning('Steam 商店修复 → Steam 正在运行')
            raise ToolboxError(
                code='STEAM_RUNNING',
                message='请先关闭 Steam 后再操作',
                detail='检测到 Steam 进程正在运行',
            )

        # 清理 htmlcache 缓存
        result = await self._clear_htmlcache()

        if result.success:
            self._logger.info('Steam 商店修复 → 成功')
            return {
                'success': True,
                'message': 'Steam 商店已修复，请重启 Steam',
            }
        else:
            self._logger.error(
                f'Steam 商店修复 → 失败 (返回码 {result.return_code})'
            )
            raise ToolboxError(
                code='COMMAND_FAILED',
                message='Steam 修复失败，请查看日志',
                detail=f'清理缓存返回码 {result.return_code}: {result.stderr}',
            )

    async def _is_steam_running(self) -> bool:
        """检测 Steam 进程是否正在运行。

        通过 pgrep 检测 steam 进程。

        Returns:
            True 如果 Steam 正在运行
        """
        result = await self._executor.execute(
            f'pgrep -x {STEAM_PROCESS}'
        )
        # pgrep 返回码 0 表示找到进程
        return result.success

    async def _clear_htmlcache(self) -> CommandResult:
        """清理 Steam htmlcache 缓存目录。

        如果缓存目录不存在则视为成功（无需清理）。
        使用 rm -rf 删除整个 htmlcache 目录。

        Returns:
            CommandResult 执行结果
        """
        # 检查缓存目录是否存在
        if not os.path.exists(HTMLCACHE_PATH):
            self._logger.info('htmlcache 目录不存在，无需清理')
            return CommandResult(
                success=True,
                stdout='缓存目录不存在，无需清理',
                stderr='',
                return_code=0,
            )

        self._logger.info(f'清理缓存目录: {HTMLCACHE_PATH}')
        # 删除 htmlcache 目录内容
        command = f'rm -rf {HTMLCACHE_PATH}'
        return await self._executor.execute(command)
