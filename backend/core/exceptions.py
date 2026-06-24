"""自定义异常类 — 统一错误封装。

所有后端模块内部抛出 ToolboxError，由 Plugin 方法层捕获
并转换为 OperationResult dict 返回前端，确保不向用户暴露异常栈。
"""

from typing import Optional


class ToolboxError(Exception):
    """工具箱统一异常。

    封装错误代码、用户友好提示和技术详情。

    Attributes:
        code: 错误代码，如 'PASSWORD_TOO_SHORT'，对应错误代码表
        message: 面向用户的友好提示文案
        detail: 技术详情（仅写入日志，不展示给用户）
    """

    def __init__(self, code: str, message: str, detail: Optional[str] = None):
        """初始化异常。

        Args:
            code: 错误代码（大写下划线格式）
            message: 面向用户的中文提示
            detail: 技术详情，用于日志记录
        """
        self.code = code
        self.message = message
        self.detail = detail if detail is not None else message
        super().__init__(self.message)

    def to_dict(self) -> dict:
        """转换为字典格式，用于序列化返回。

        Returns:
            包含 code、message、detail 的字典
        """
        return {
            'code': self.code,
            'message': self.message,
            'detail': self.detail,
        }

    def __str__(self) -> str:
        """返回错误描述字符串。"""
        return f'[{self.code}] {self.message}'
