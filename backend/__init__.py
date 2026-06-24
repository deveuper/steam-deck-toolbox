"""Steam Deck 工具箱 — 后端 Python 包。

本包包含 Decky Loader 插件的后端代码，提供系统命令执行、
密码修改、Decky 安装、系统信息采集、Steam 修复等功能。

模块结构：
    - main: 插件入口，Plugin 类，RPC 方法路由
    - core: 核心引擎（命令执行、日志、异常）
    - modules: 功能模块（密码/Decky/系统信息/Steam修复）
"""

__version__ = '1.0.0'
