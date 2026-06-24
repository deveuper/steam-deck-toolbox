"""Decky Loader 安装模块 — P0-2。

检测 Decky Loader 安装状态，执行官方安装脚本。

检测方式：
    systemctl is-active plugin_loader（返回码 0 表示已安装运行中）

安装方式：
    curl -L 官方安装脚本 | sh
"""

import re

from backend.core.command_executor import CommandResult, CommandExecutor
from backend.core.exceptions import ToolboxError
from backend.core.logger import PluginLogger

# Decky Loader 官方安装脚本 URL
INSTALL_URL = (
    'https://github.com/SteamDeckHomebrew/decky-loader'
    '/releases/latest/download/prerelease.sh'
)

# 安装超时时间（秒），下载脚本可能较慢
INSTALL_TIMEOUT = 120


class DeckyInstaller:
    """Decky Loader 安装器。

    提供安装状态检测和安装执行两个核心方法。
    """

    def __init__(self, executor: CommandExecutor, logger: PluginLogger):
        """初始化 Decky 安装器。

        Args:
            executor: 命令执行引擎
            logger: 日志记录器
        """
        self._executor = executor
        self._logger = logger

    async def check_installed(self) -> dict:
        """检测 Decky Loader 是否已安装。

        通过检查 plugin_loader 服务状态判断安装情况。

        Returns:
            DeckyStatus 字典，包含 installed 和 version（如已安装）
        """
        self._logger.info('检测 Decky 安装状态 → 开始')

        result = await self._executor.execute(
            'systemctl is-active plugin_loader'
        )

        if result.success and result.stdout.strip() == 'active':
            # 已安装且运行中，尝试获取版本号
            version = await self._get_decky_version()
            self._logger.info('检测 Decky 安装状态 → 已安装')
            return {
                'installed': True,
                'version': version,
            }
        else:
            self._logger.info('检测 Decky 安装状态 → 未安装')
            return {
                'installed': False,
            }

    async def install(self) -> dict:
        """执行 Decky Loader 安装。

        通过 curl 下载官方安装脚本并执行。

        Returns:
            OperationResult 字典

        Raises:
            ToolboxError: 安装超时或失败
        """
        self._logger.info('安装 Decky Loader → 开始')

        # 先检查是否已安装
        status = await self.check_installed()
        if status.get('installed'):
            self._logger.warning('安装 Decky Loader → 已安装，跳过')
            raise ToolboxError(
                code='DECKY_ALREADY_INSTALLED',
                message='Decky Loader 已安装',
                detail=f'已安装版本: {status.get("version", "未知")}',
            )

        # 执行安装脚本
        result = await self._run_install_script()

        if result.success:
            self._logger.info('安装 Decky Loader → 成功')
            return {
                'success': True,
                'message': 'Decky Loader 安装成功，请重启 Steam Deck 以完成安装',
            }
        else:
            # 判断是否网络错误
            error_code = 'COMMAND_FAILED'
            if 'curl' in result.stderr.lower() or 'network' in result.stderr.lower():
                error_code = 'NETWORK_ERROR'
                message = '网络连接失败，请检查网络'
            else:
                message = 'Decky 安装失败，请查看日志'

            self._logger.error(
                f'安装 Decky Loader → 失败 (返回码 {result.return_code})'
            )
            raise ToolboxError(
                code=error_code,
                message=message,
                detail=f'安装脚本返回码 {result.return_code}: {result.stderr[:500]}',
            )

    async def _run_install_script(self) -> CommandResult:
        """执行 Decky Loader 安装脚本。

        通过 curl 下载并管道给 sh 执行，使用 sudo 提权。

        Returns:
            CommandResult 执行结果
        """
        command = f'curl -L {INSTALL_URL} | sh'
        self._logger.info(f'下载并执行安装脚本')
        return await self._executor.execute_with_sudo(
            command, timeout=INSTALL_TIMEOUT
        )

    async def _get_decky_version(self) -> str:
        """获取已安装的 Decky Loader 版本号。

        尝试从 decky 服务或配置文件读取版本信息。

        Returns:
            版本号字符串，获取失败返回 '未知'
        """
        try:
            # 尝试读取 decky 版本文件
            result = await self._executor.execute(
                'cat /home/deck/homebrew/decky/loader/version'
            )
            if result.success and result.stdout.strip():
                return result.stdout.strip()

            # 尝试通过 systemctl 获取
            result = await self._executor.execute(
                'systemctl show plugin_loader --property=Version'
            )
            if result.success:
                version_match = re.search(r'Version=(.+)', result.stdout)
                if version_match:
                    return version_match.group(1).strip()
        except Exception:
            pass

        return '未知'
