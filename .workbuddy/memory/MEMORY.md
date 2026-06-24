# Steam Deck 工具箱 — 项目长期记忆

## 项目信息
- 目录：E:\ClawProjects\SteamdeckAPP
- 类型：Decky Loader 插件（GPL-3.0 开源）
- 技术栈：React 18 + TypeScript 5 + Python 3.11+ + Rollup 4
- 状态：MVP 开发完成，57 测试通过，待真机测试和发布

## 技术约定
- 后端仅用 Python 标准库，无 pip 依赖
- 前后端通过 Decky RPC 通信（call ↔ async method）
- 后端不抛异常到前端，统一返回 OperationResult dict
- 密码等敏感信息不入日志
- 操作类功能必须前端二次确认
- 命令执行通过 CommandExecutor 统一引擎（超时/日志/危险命令拦截）

## 文件结构
- backend/ — Python 后端（core/ + modules/）
- src/ — React 前端（components/ + hooks/ + types/ + utils/）
- install-guide/ — 零命令行安装引导（HTML + CSS + Shell）
- tests/ — pytest 测试（57 用例）
- docs/ — PRD + 架构设计文档

## Decky 插件开发要点
- 插件模板：https://github.com/SteamDeckHomebrew/decky-plugin-template
- 插件数据库（提交发布）：https://github.com/SteamDeckHomebrew/decky-plugin-database
- plugin.json 中 api_version: 2
- 后端 import decky 模块由运行时注入，测试时需 mock
- SteamOS deck 用户默认免密 sudo
