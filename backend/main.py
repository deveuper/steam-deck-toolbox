"""Steam Deck 工具箱 — 插件入口。

Plugin 类作为 Decky Loader 插件入口，持有所有功能模块实例，
注册 5 个 RPC 方法供前端调用。

生命周期方法:
    - _main(): 插件加载时初始化
    - _unload(): 插件卸载时清理
    - _uninstall(): 插件卸载删除时执行
"""

import decky

from backend.core.command_executor import CommandExecutor
from backend.core.exceptions import ToolboxError
from backend.core.logger import PluginLogger
from backend.modules.decky_installer import DeckyInstaller
from backend.modules.password_manager import PasswordManager
from backend.modules.steam_repair import SteamRepair
from backend.modules.system_info import SystemInfoCollector


class Plugin:
    """Steam Deck 工具箱插件主类。

    管理 CommandExecutor、Logger 和各功能模块的生命周期，
    并将 5 个 RPC 方法暴露给前端。
    """

    # 各功能模块实例
    _executor: CommandExecutor
    _logger: PluginLogger
    _password_mgr: PasswordManager
    _decky_installer: DeckyInstaller
    _system_info: SystemInfoCollector
    _steam_repair: SteamRepair

    async def _main(self) -> None:
        """插件加载时初始化。

        创建日志记录器、命令执行引擎和各功能模块实例。
        """
        # 初始化日志记录器（使用 Decky 注入的 logger）
        self._logger = PluginLogger(
            decky_logger=decky.logger, module_name='Toolbox'
        )
        self._logger.info('插件初始化 → 开始')

        # 初始化命令执行引擎
        self._executor = CommandExecutor(self._logger)

        # 初始化各功能模块
        self._password_mgr = PasswordManager(self._executor, self._logger)
        self._decky_installer = DeckyInstaller(self._executor, self._logger)
        self._system_info = SystemInfoCollector(self._executor, self._logger)
        self._steam_repair = SteamRepair(self._executor, self._logger)

        self._logger.info('插件初始化 → 成功')

    async def _unload(self) -> None:
        """插件卸载时清理资源。"""
        self._logger.info('插件卸载 → 完成')

    async def _uninstall(self) -> None:
        """插件被卸载删除时执行清理。"""
        self._logger.info('插件卸载删除 → 完成')

    # ==================== RPC 方法 ====================

    async def get_system_info(self) -> dict:
        """P0-3: 采集并返回全部系统信息。

        Returns:
            SystemInfo 字典，包含 cpu/memory/storage/battery/os
        """
        self._logger.info('RPC: get_system_info → 调用')
        try:
            return await self._system_info.collect()
        except ToolboxError as e:
            self._logger.error(f'RPC: get_system_info → 失败: {e}')
            return {'error': e.message}
        except Exception as e:
            self._logger.error(f'RPC: get_system_info → 异常: {e}')
            return {'error': '系统信息采集失败'}

    async def change_password(self, new_password: str) -> dict:
        """P0-1: 修改 deck 用户密码。

        Args:
            new_password: 新密码字符串

        Returns:
            OperationResult 字典
        """
        self._logger.info('RPC: change_password → 调用（密码不入日志）')
        try:
            return await self._password_mgr.change_password(new_password)
        except ToolboxError as e:
            self._logger.error(f'RPC: change_password → 失败: {e.code}')
            return {
                'success': False,
                'message': e.message,
                'error_code': e.code,
                'error_detail': e.detail,
            }
        except Exception as e:
            self._logger.error(f'RPC: change_password → 异常: {e}')
            return {
                'success': False,
                'message': '密码修改失败，请查看日志',
                'error_code': 'COMMAND_FAILED',
                'error_detail': str(e),
            }

    async def check_decky_installed(self) -> dict:
        """P0-2: 检查 Decky Loader 安装状态。

        Returns:
            DeckyStatus 字典，包含 installed 和 version（如已安装）
        """
        self._logger.info('RPC: check_decky_installed → 调用')
        try:
            return await self._decky_installer.check_installed()
        except ToolboxError as e:
            self._logger.error(f'RPC: check_decky_installed → 失败: {e.code}')
            return {'installed': False}
        except Exception as e:
            self._logger.error(f'RPC: check_decky_installed → 异常: {e}')
            return {'installed': False}

    async def install_decky(self) -> dict:
        """P0-2: 执行 Decky Loader 安装。

        Returns:
            OperationResult 字典
        """
        self._logger.info('RPC: install_decky → 调用')
        try:
            return await self._decky_installer.install()
        except ToolboxError as e:
            self._logger.error(f'RPC: install_decky → 失败: {e.code}')
            return {
                'success': False,
                'message': e.message,
                'error_code': e.code,
                'error_detail': e.detail,
            }
        except Exception as e:
            self._logger.error(f'RPC: install_decky → 异常: {e}')
            return {
                'success': False,
                'message': 'Decky 安装失败，请查看日志',
                'error_code': 'COMMAND_FAILED',
                'error_detail': str(e),
            }

    async def repair_steam_store(self) -> dict:
        """P0-4: 清理 Steam 缓存，修复商店加载异常。

        Returns:
            OperationResult 字典
        """
        self._logger.info('RPC: repair_steam_store → 调用')
        try:
            return await self._steam_repair.repair()
        except ToolboxError as e:
            self._logger.error(f'RPC: repair_steam_store → 失败: {e.code}')
            return {
                'success': False,
                'message': e.message,
                'error_code': e.code,
                'error_detail': e.detail,
            }
        except Exception as e:
            self._logger.error(f'RPC: repair_steam_store → 异常: {e}')
            return {
                'success': False,
                'message': 'Steam 修复失败，请查看日志',
                'error_code': 'COMMAND_FAILED',
                'error_detail': str(e),
            }
