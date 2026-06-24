"""日志封装 — 基于 Decky logger 的统一日志接口。

封装 decky.logger，提供统一的 info/error/warning/debug 方法，
并自动添加模块名前缀，格式为 [模块名] 操作描述 → 结果。

安全约定：密码等敏感信息绝对不写入日志。
"""

import logging
from typing import Any


class PluginLogger:
    """插件日志记录器，封装 Decky 提供的 logger。

    如果 Decky logger 不可用（本地调试场景），则回退到标准 logging。
    """

    def __init__(self, decky_logger: Any = None, module_name: str = 'Toolbox'):
        """初始化日志记录器。

        Args:
            decky_logger: Decky 运行时注入的 logger 对象
            module_name: 模块名称，用作日志前缀
        """
        self._decky_logger = decky_logger
        self._module_name = module_name
        # 本地调试回退：使用标准 logging
        self._fallback_logger = logging.getLogger(f'toolbox.{module_name}')

    def _format(self, msg: str) -> str:
        """格式化日志消息，添加模块名前缀。

        Args:
            msg: 原始日志消息

        Returns:
            格式化后的消息，如 '[PasswordManager] 修改密码 → 成功'
        """
        return f'[{self._module_name}] {msg}'

    def info(self, msg: str) -> None:
        """记录信息级别日志。

        Args:
            msg: 日志消息
        """
        formatted = self._format(msg)
        if self._decky_logger is not None:
            self._decky_logger.info(formatted)
        else:
            self._fallback_logger.info(formatted)

    def error(self, msg: str) -> None:
        """记录错误级别日志。

        Args:
            msg: 日志消息
        """
        formatted = self._format(msg)
        if self._decky_logger is not None:
            self._decky_logger.error(formatted)
        else:
            self._fallback_logger.error(formatted)

    def warning(self, msg: str) -> None:
        """记录警告级别日志。

        Args:
            msg: 日志消息
        """
        formatted = self._format(msg)
        if self._decky_logger is not None:
            self._decky_logger.warning(formatted)
        else:
            self._fallback_logger.warning(formatted)

    def debug(self, msg: str) -> None:
        """记录调试级别日志。

        Args:
            msg: 日志消息
        """
        formatted = self._format(msg)
        if self._decky_logger is not None:
            self._decky_logger.debug(formatted)
        else:
            self._fallback_logger.debug(formatted)
