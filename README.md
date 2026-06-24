# Steam Deck 工具箱

> 免费开源的 Steam Deck 增强工具集，以 [Decky Loader](https://github.com/SteamDeckHomebrew/decky-loader) 插件形式开发。

## 功能一览

| 功能 | 说明 |
|------|------|
| 🔧 一键修改密码 | 图形化界面修改 deck 用户密码，告别命令行 |
| 📦 一键安装 Decky | 自动下载安装 Decky Loader 插件系统 |
| 📊 系统信息查看 | 实时展示 CPU/内存/存储/电池/系统版本，5秒自动刷新 |
| 🛒 Steam 商店修复 | 一键清理 Steam 缓存，修复商店加载异常 |

## 安装方式

### 方式一：通过 Decky 插件商店安装（推荐）

1. 确保已安装 [Decky Loader](https://github.com/SteamDeckHomebrew/decky-loader)
2. 在 Decky 插件商店搜索「Steam Deck 工具箱」
3. 点击安装即可

### 方式二：手动安装

1. 从 [GitHub Releases](../../releases) 下载最新版本
2. 将插件包解压到 Decky 插件目录（`~/homebrew/plugins/`）
3. 重启 Steam Deck

### 方式三：一键安装脚本

1. 切换到桌面模式
2. 打开终端，运行安装脚本：

```bash
sh -c "$(curl -fsSL https://raw.githubusercontent.com/your-repo/SteamdeckAPP/main/install-guide/install.sh)"
```

## 开发指南

### 环境要求

- Node.js 18+
- Python 3.11+（SteamOS 自带）

### 构建

```bash
# 安装依赖
npm install

# 构建插件
npm run build
```

构建产物在 `dist/` 目录中。

### 项目结构

```
SteamdeckAPP/
├── backend/          # Python 后端代码
│   ├── core/         # 核心引擎（命令执行/日志/异常）
│   └── modules/      # 功能模块
├── src/              # React + TypeScript 前端代码
│   ├── components/   # UI 组件
│   ├── hooks/        # 自定义 Hook
│   ├── types/        # 类型定义
│   └── utils/        # 工具函数
├── defaults/         # 默认配置
├── install-guide/    # 安装引导网页
└── plugin.json       # 插件元数据
```

## 技术栈

- **前端**：React 18 + TypeScript 5 + @decky/ui + Rollup 4
- **后端**：Python 3.11+（仅标准库）
- **通信**：Decky RPC（前端 `call()` ↔ 后端 Python 方法）

## 开源协议

本项目基于 [GPL-3.0](./LICENSE) 协议开源，欢迎社区贡献。
