# Steam Deck 工具箱 - 系统架构设计文档

> **版本**：v1.0  
> **日期**：2025-01-15  
> **状态**：已确认  
> **作者**：架构师 高见远（Gao）  
> **上游文档**：[PRD.md](./PRD.md)

---

## 目录

1. [实现方案与框架选型](#1-实现方案与框架选型)
2. [文件列表及相对路径](#2-文件列表及相对路径)
3. [数据结构与接口](#3-数据结构与接口)
4. [程序调用流程](#4-程序调用流程)
5. [任务列表](#5-任务列表)
6. [依赖包列表](#6-依赖包列表)
7. [共享知识（跨文件约定）](#7-共享知识跨文件约定)
8. [待明确事项](#8-待明确事项)

---

## 1. 实现方案与框架选型

### 1.1 整体架构概述

本项目采用 **Decky Loader 插件架构**，分为三层：

- **前端层**：React + TypeScript，通过 `decky-frontend-lib` / `@decky/ui` 渲染到 Steam UI 中
- **后端层**：Python，通过 Decky Plugin API 执行系统命令
- **通信层**：Decky 内置 RPC 机制，前端通过 `call()` 调用后端 Python 方法

```
┌─────────────────────────────────────────────────────┐
│                   Steam Deck (SteamOS)               │
│  ┌───────────────────────────────────────────────┐   │
│  │            Decky Loader 运行时                  │   │
│  │  ┌─────────────┐      ┌──────────────────┐    │   │
│  │  │  前端 (React) │◄────►│  后端 (Python)    │    │   │
│  │  │  TypeScript  │ RPC  │  Plugin Backend   │    │   │
│  │  │              │      │                   │    │   │
│  │  │ • 系统信息页  │      │ • 命令执行引擎     │    │   │
│  │  │ • 密码修改页  │      │ • 功能模块管理     │    │   │
│  │  │ • Decky安装页 │      │ • 日志与错误处理   │    │   │
│  │  │ • Steam修复页 │      │                   │    │   │
│  │  └─────────────┘      └────────┬──────────┘    │   │
│  │                                │ subprocess     │   │
│  │                    ┌───────────▼───────────┐    │   │
│  │                    │   SteamOS 系统命令     │    │   │
│  │                    │  passwd / lscpu / df  │    │   │
│  │                    │  curl / rm / systemctl │    │   │
│  │                    └───────────────────────┘    │   │
│  └───────────────────────────────────────────────┘   │
│                                                       │
│  ┌───────────────────────────────────────────────┐   │
│  │         安装引导网页 (独立部署)                 │   │
│  │   GitHub Pages → 静态 HTML + install.sh       │   │
│  └───────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────┘
```

### 1.2 整体架构图（Mermaid）

```mermaid
graph TB
    subgraph "Steam Deck 设备"
        subgraph "Decky Loader 运行时"
            FE["前端层<br/>React + TypeScript<br/>@decky/ui 组件库"]
            RPC["通信层<br/>Decky RPC<br/>call() ↔ Python 方法"]
            BE["后端层<br/>Python<br/>Plugin 类"]
            
            subgraph "后端核心引擎"
                CE["CommandExecutor<br/>命令执行引擎"]
                LOG["Logger<br/>日志记录器"]
                EXC["Exceptions<br/>自定义异常"]
            end
            
            subgraph "后端功能模块"
                PM["PasswordManager<br/>密码修改 P0-1"]
                DI["DeckyInstaller<br/>Decky安装 P0-2"]
                SI["SystemInfoCollector<br/>系统信息 P0-3"]
                SR["SteamRepair<br/>Steam修复 P0-4"]
            end
        end
        
        OS["SteamOS 系统层<br/>passwd / lscpu / free<br/>df / curl / rm"]
    end
    
    subgraph "外部分发"
        WEB["安装引导网页<br/>GitHub Pages"]
        GH["GitHub Releases<br/>插件构建产物"]
    end
    
    FE <-->|call / 返回JSON| RPC
    RPC <-->|方法调用| BE
    BE --> CE
    BE --> PM
    BE --> DI
    BE --> SI
    BE --> SR
    PM --> CE
    DI --> CE
    SI --> CE
    SR --> CE
    CE -->|subprocess| OS
    CE --> LOG
    
    WEB -->|引导用户| GH
    GH -->|安装包| DeckyLoader["Decky 插件目录"]
    
    style FE fill:#1b2838,color:#fff
    style BE fill:#1b2838,color:#fff
    style CE fill:#2a475e,color:#fff
    style OS fill:#66c0f4,color:#000
```

### 1.3 技术栈选择及理由

| 层次 | 技术 | 版本 | 选择理由 |
|------|------|------|---------|
| **前端框架** | React | ^18.2.0 | Decky 插件标准要求；生态成熟，组件丰富 |
| **前端语言** | TypeScript | ^5.3.0 | 类型安全，减少运行时错误；Decky 模板默认 |
| **UI 组件库** | @decky/ui | ^1.0.0 | Decky 官方组件库，与 Steam UI 风格一致 |
| **前端 API** | @decky/api | ^1.0.0 | Decky 官方 RPC 封装，前后端通信标准方式 |
| **图标库** | react-icons | ^4.12.0 | 丰富的图标集，含 FontAwesome/Material 等 |
| **构建工具** | Rollup | ^4.0.0 | Decky 模板标准构建工具，输出单文件 JS |
| **后端语言** | Python | 3.11+ | Decky 后端标准语言；SteamOS 自带 Python 3 |
| **后端框架** | Decky Plugin API | v2 | Decky 官方插件后端 API |
| **命令执行** | asyncio.subprocess | 内置 | 异步执行系统命令，支持超时控制 |
| **安装引导** | 原生 HTML/CSS | - | 轻量独立页面，无需框架，GitHub Pages 部署 |
| **CI/CD** | GitHub Actions | - | 自动构建插件并发布到 GitHub Releases |
| **开源协议** | GPL-3.0 | - | 社区工具常用协议，保护开源属性 |

### 1.4 Decky 插件架构说明

#### 前后端通信机制

Decky Loader 插件采用 **RPC（远程过程调用）模式** 实现前后端通信：

```
前端 (TypeScript)                          后端 (Python)
┌──────────────┐                    ┌──────────────────┐
│ call<T>(     │  ──── 序列化 ────► │ async def method │
│   "method",  │                    │   (self, args)   │
│   ...args    │                    │   → return dict  │
│ )            │  ◄── 反序列化 ──── │                  │
└──────────────┘                    └──────────────────┘
```

**前端调用方式**：
```typescript
import { call } from "@decky/api";

// 调用后端 Python 方法
const result = await call<SystemInfo>("get_system_info");
```

**后端定义方式**：
```python
class Plugin:
    async def get_system_info(self) -> dict:
        # 执行系统命令采集信息
        return { "cpu": {...}, "memory": {...} }
```

#### 权限模型

| 操作 | 权限需求 | 实现方式 |
|------|---------|---------|
| 修改 deck 用户密码 | root | `echo "deck:pwd" \| sudo chpasswd`（Steam Deck 默认免密 sudo） |
| 安装 Decky Loader | root | 官方安装脚本内部使用 `sudo` |
| 采集系统信息 | 普通用户 | 直接读取 `/proc`、`/sys`、`lscpu`、`free`、`df` |
| 清理 Steam 缓存 | 普通用户 | 删除 `~/.local/share/Steam/config/htmlcache` |

> **关键约束**：Decky 插件后端 Python 代码以 `deck` 用户身份运行。Steam Deck 默认配置下 `deck` 用户拥有免密 `sudo` 权限，因此需提权的操作通过 `sudo` 前缀实现。

#### 模块化设计

每个功能（P0-1 ~ P0-4）为独立的 Python 模块，通过 `CommandExecutor` 统一执行系统命令。新增功能只需：
1. 在 `backend/modules/` 下新建模块文件
2. 在 `main.py` 中注册方法
3. 在前端新建对应页面组件

---

## 2. 文件列表及相对路径

### 2.1 项目根目录配置文件

| 文件路径 | 说明 | 优先级 |
|---------|------|--------|
| `package.json` | Node.js 依赖声明 + 构建脚本 | P0 |
| `plugin.json` | Decky 插件元数据（名称、版本、API版本） | P0 |
| `rollup.config.mjs` | Rollup 构建配置（Decky 前端打包） | P0 |
| `tsconfig.json` | TypeScript 编译器配置 | P0 |
| `.gitignore` | Git 忽略规则 | P0 |
| `README.md` | 项目说明文档 | P0 |
| `LICENSE` | GPL-3.0 开源协议文本 | P0 |

### 2.2 后端 Python 代码 (`backend/`)

| 文件路径 | 说明 | 对应需求 | 优先级 |
|---------|------|---------|--------|
| `backend/__init__.py` | Python 包标记 | P0-5 | P0 |
| `backend/main.py` | 插件入口，Plugin 类，方法路由 | P0-5 | P0 |
| `backend/requirements.txt` | Python 依赖声明 | P0-5 | P0 |
| `backend/core/__init__.py` | 核心引擎包标记 | P0-5 | P0 |
| `backend/core/command_executor.py` | 统一命令执行引擎（超时/日志/错误捕获） | P0-5 | P0 |
| `backend/core/logger.py` | 日志工具（封装 decky logger） | P0-5 | P0 |
| `backend/core/exceptions.py` | 自定义异常类 | P0-5 | P0 |
| `backend/modules/__init__.py` | 功能模块包标记 | P0-5 | P0 |
| `backend/modules/password_manager.py` | 密码修改模块 | P0-1 | P0 |
| `backend/modules/decky_installer.py` | Decky Loader 安装模块 | P0-2 | P0 |
| `backend/modules/system_info.py` | 系统信息采集模块 | P0-3 | P0 |
| `backend/modules/steam_repair.py` | Steam 商店修复模块 | P0-4 | P0 |

### 2.3 前端 React/TypeScript 代码 (`src/`)

| 文件路径 | 说明 | 对应需求 | 优先级 |
|---------|------|---------|--------|
| `src/index.tsx` | 插件注册入口（Decky mount） | P0-5 | P0 |
| `src/App.tsx` | 主应用组件 + Tab 导航 | P0-5 | P0 |
| `src/components/layout/Sidebar.tsx` | 左侧导航栏 | P0-5 | P0 |
| `src/components/layout/PageContainer.tsx` | 页面容器包装器 | P0-5 | P0 |
| `src/components/pages/SystemInfoPage.tsx` | 系统信息 Dashboard 页 | P0-3 | P0 |
| `src/components/pages/PasswordPage.tsx` | 密码修改页 | P0-1 | P0 |
| `src/components/pages/DeckyInstallPage.tsx` | Decky 安装页 | P0-2 | P0 |
| `src/components/pages/SteamRepairPage.tsx` | Steam 修复页 | P0-4 | P0 |
| `src/components/shared/InfoCard.tsx` | 可复用信息卡片 | P0-5 | P0 |
| `src/components/shared/ConfirmDialog.tsx` | 确认对话框 | P0-5 | P0 |
| `src/components/shared/ProgressBar.tsx` | 进度条组件 | P0-5 | P0 |
| `src/components/shared/StatusBadge.tsx` | 状态徽章组件 | P0-5 | P0 |
| `src/hooks/useSystemInfo.ts` | 系统信息轮询 Hook | P0-3 | P0 |
| `src/hooks/useAsyncAction.ts` | 异步操作 Hook（loading/error） | P0-5 | P0 |
| `src/types/index.ts` | 共享 TypeScript 类型定义 | P0-5 | P0 |
| `src/utils/api.ts` | 后端 API 调用封装 | P0-5 | P0 |
| `src/utils/constants.ts` | 常量定义（Tab ID、刷新间隔等） | P0-5 | P0 |

### 2.4 默认配置

| 文件路径 | 说明 | 优先级 |
|---------|------|--------|
| `defaults/defaults.json` | 插件默认配置（刷新间隔、模块开关等） | P0 |

### 2.5 安装引导网页 (`install-guide/`)

| 文件路径 | 说明 | 对应需求 | 优先级 |
|---------|------|---------|--------|
| `install-guide/index.html` | 引导落地页（3步安装教程 + 下载按钮） | P0-6 | P0 |
| `install-guide/style.css` | 落地页样式 | P0-6 | P0 |
| `install-guide/install.sh` | 一键安装脚本（下载+安装插件） | P0-6 | P0 |

### 2.6 CI/CD 与开发配置

| 文件路径 | 说明 | 优先级 |
|---------|------|--------|
| `.github/workflows/build.yml` | CI 构建 + 发布到 GitHub Releases | P0 |
| `.vscode/settings.json` | VS Code 工作区配置 | P1 |

### 2.7 目录结构总览

```
SteamdeckAPP/
├── .github/
│   └── workflows/
│       └── build.yml
├── .vscode/
│   └── settings.json
├── .gitignore
├── backend/
│   ├── __init__.py
│   ├── main.py
│   ├── requirements.txt
│   ├── core/
│   │   ├── __init__.py
│   │   ├── command_executor.py
│   │   ├── logger.py
│   │   └── exceptions.py
│   └── modules/
│       ├── __init__.py
│       ├── password_manager.py
│       ├── decky_installer.py
│       ├── system_info.py
│       └── steam_repair.py
├── defaults/
│   └── defaults.json
├── src/
│   ├── index.tsx
│   ├── App.tsx
│   ├── components/
│   │   ├── layout/
│   │   │   ├── Sidebar.tsx
│   │   │   └── PageContainer.tsx
│   │   ├── pages/
│   │   │   ├── SystemInfoPage.tsx
│   │   │   ├── PasswordPage.tsx
│   │   │   ├── DeckyInstallPage.tsx
│   │   │   └── SteamRepairPage.tsx
│   │   └── shared/
│   │       ├── InfoCard.tsx
│   │       ├── ConfirmDialog.tsx
│   │       ├── ProgressBar.tsx
│   │       └── StatusBadge.tsx
│   ├── hooks/
│   │   ├── useSystemInfo.ts
│   │   └── useAsyncAction.ts
│   ├── types/
│   │   └── index.ts
│   └── utils/
│       ├── api.ts
│       └── constants.ts
├── install-guide/
│   ├── index.html
│   ├── style.css
│   └── install.sh
├── package.json
├── plugin.json
├── rollup.config.mjs
├── tsconfig.json
├── README.md
└── LICENSE
```

---

## 3. 数据结构与接口

### 3.1 后端 Python 类设计（类图）

```mermaid
classDiagram
    class Plugin {
        -CommandExecutor cmd_executor
        -Logger logger
        -PasswordManager password_mgr
        -DeckyInstaller decky_installer
        -SystemInfoCollector system_info
        -SteamRepair steam_repair
        +_main() async void
        +_unload() async void
        +_uninstall() async void
        +get_system_info() async dict
        +change_password(new_password: str) async dict
        +check_decky_installed() async dict
        +install_decky() async dict
        +repair_steam_store() async dict
    }

    class CommandExecutor {
        -Logger logger
        +execute(command: str, timeout: int) async CommandResult
        +execute_with_sudo(command: str, timeout: int) async CommandResult
        -_validate_command(command: str) bool
    }

    class CommandResult {
        +bool success
        +str stdout
        +str stderr
        +int return_code
        +to_dict() dict
    }

    class PluginLogger {
        -logger decky_logger
        +info(msg: str) void
        +error(msg: str) void
        +warning(msg: str) void
        +debug(msg: str) void
    }

    class ToolboxError {
        +str code
        +str message
        +str detail
        +to_dict() dict
    }

    class PasswordManager {
        -CommandExecutor executor
        -Logger logger
        +change_password(new_password: str) async dict
        -_validate_password(password: str) bool
        -_execute_passwd(password: str) async CommandResult
    }

    class DeckyInstaller {
        -CommandExecutor executor
        -Logger logger
        -str INSTALL_URL
        +check_installed() async dict
        +install() async dict
        -_run_install_script() async CommandResult
    }

    class SystemInfoCollector {
        -CommandExecutor executor
        -Logger logger
        +collect() async dict
        -_get_cpu_info() async dict
        -_get_memory_info() async dict
        -_get_storage_info() async dict
        -_get_battery_info() async dict
        -_get_os_info() async dict
    }

    class SteamRepair {
        -CommandExecutor executor
        -Logger logger
        +repair() async dict
        -_clear_htmlcache() async CommandResult
        -_clear_download_cache() async CommandResult
    }

    Plugin --> CommandExecutor : 持有
    Plugin --> PasswordManager : 持有
    Plugin --> DeckyInstaller : 持有
    Plugin --> SystemInfoCollector : 持有
    Plugin --> SteamRepair : 持有
    PasswordManager --> CommandExecutor : 使用
    DeckyInstaller --> CommandExecutor : 使用
    SystemInfoCollector --> CommandExecutor : 使用
    SteamRepair --> CommandExecutor : 使用
    CommandExecutor --> CommandResult : 返回
    CommandExecutor --> PluginLogger : 使用
    PasswordManager ..> ToolboxError : 抛出
    DeckyInstaller ..> ToolboxError : 抛出
    SteamRepair ..> ToolboxError : 抛出
```

### 3.2 前端 React 组件树

```
App (Tab 导航根容器)
├── Sidebar (左侧导航栏)
│   └── NavigationButtons (Tab 切换按钮)
├── PageContainer (页面容器：标题 + 内容)
│   ├── SystemInfoPage (系统信息 Dashboard)
│   │   ├── InfoCard × N (CPU/内存/存储/电池/系统版本卡片)
│   │   └── StatusBadge (在线状态徽章)
│   ├── PasswordPage (密码修改页)
│   │   ├── PasswordInput × 2 (新密码 / 确认密码)
│   │   ├── ConfirmDialog (二次确认弹窗)
│   │   └── StatusBadge (操作结果状态)
│   ├── DeckyInstallPage (Decky 安装页)
│   │   ├── StatusBadge (Decky 安装状态)
│   │   ├── ProgressBar (安装进度)
│   │   └── ConfirmDialog (安装确认)
│   └── SteamRepairPage (Steam 修复页)
│       ├── ConfirmDialog (修复确认)
│       ├── ProgressBar (修复进度)
│       └── StatusBadge (修复结果)
└── (Shared Components)
    ├── InfoCard (可复用信息卡片)
    ├── ConfirmDialog (确认对话框)
    ├── ProgressBar (进度条)
    └── StatusBadge (状态徽章)
```

### 3.3 前后端通信 API 定义

| 方法名 | 方向 | 参数 | 返回值 | 对应需求 | 说明 |
|--------|------|------|--------|---------|------|
| `get_system_info` | FE → BE | 无 | `SystemInfo` | P0-3 | 采集并返回全部系统信息 |
| `change_password` | FE → BE | `new_password: str` | `OperationResult` | P0-1 | 修改 deck 用户密码 |
| `check_decky_installed` | FE → BE | 无 | `DeckyStatus` | P0-2 | 检查 Decky Loader 安装状态 |
| `install_decky` | FE → BE | 无 | `OperationResult` | P0-2 | 执行 Decky Loader 安装 |
| `repair_steam_store` | FE → BE | 无 | `OperationResult` | P0-4 | 清理 Steam 缓存修复商店 |

### 3.4 数据结构定义

**SystemInfo（系统信息）**：
```typescript
interface SystemInfo {
  cpu: {
    model: string;          // CPU 型号，如 "AMD Custom APU 0405"
    core_count: number;     // 核心数
    usage: number;          // 使用率 (%)，0-100
    temperature: number;    // 温度 (°C)
  };
  memory: {
    total: number;          // 总量 (GB)
    used: number;           // 已用 (GB)
    percentage: number;     // 使用率 (%)，0-100
  };
  storage: {
    total: number;          // 总量 (GB)
    used: number;           // 已用 (GB)
    percentage: number;     // 使用率 (%)，0-100
    device: string;         // 设备路径，如 "/dev/nvme0n1p8"
  };
  battery: {
    percentage: number;     // 电量 (%)，0-100
    status: string;         // 状态："Charging" | "Discharging" | "Full"
    health: string;         // 健康状态
  };
  os: {
    steamos_version: string;  // SteamOS 版本，如 "3.5.7"
    kernel_version: string;   // 内核版本，如 "6.1.52-valve16"
    hostname: string;         // 主机名
  };
}
```

**OperationResult（操作结果）**：
```typescript
interface OperationResult {
  success: boolean;        // 是否成功
  message: string;         // 结果描述（面向用户的友好文案）
  error_code?: string;     // 错误代码（失败时存在）
  error_detail?: string;   // 错误详情（失败时存在，用于日志）
}
```

**DeckyStatus（Decky 安装状态）**：
```typescript
interface DeckyStatus {
  installed: boolean;      // 是否已安装
  version?: string;        // 已安装版本号（已安装时存在）
}
```

---

## 4. 程序调用流程

### 4.1 时序图：一键修改密码（P0-1）

```mermaid
sequenceDiagram
    actor User as 用户
    participant FE as 前端 (PasswordPage)
    participant API as @decky/api (call)
    participant BE as 后端 (Plugin)
    participant PM as PasswordManager
    participant CE as CommandExecutor
    participant OS as SteamOS (passwd)

    User->>FE: 输入新密码 + 确认密码
    FE->>FE: 前端校验（非空/一致/长度≥4）
    alt 校验失败
        FE-->>User: 显示校验错误提示
    else 校验通过
        FE->>FE: 弹出 ConfirmDialog 二次确认
        User->>FE: 确认修改
        FE->>API: call("change_password", new_password)
        API->>BE: change_password(new_password)
        BE->>PM: change_password(new_password)
        PM->>PM: _validate_password(password)
        PM->>CE: execute_with_sudo("echo 'deck:pwd' | chpasswd")
        CE->>OS: sudo chpasswd
        OS-->>CE: return_code=0
        CE-->>PM: CommandResult(success=True)
        PM-->>BE: {success: True, message: "密码修改成功"}
        BE-->>API: 返回 OperationResult
        API-->>FE: OperationResult
        alt 成功
            FE-->>User: 显示"密码修改成功" + 自动返回首页
        else 失败
            FE-->>User: 显示友好错误提示
        end
    end
```

### 4.2 时序图：一键安装 Decky Loader（P0-2）

```mermaid
sequenceDiagram
    actor User as 用户
    participant FE as 前端 (DeckyInstallPage)
    participant API as @decky/api (call)
    participant BE as 后端 (Plugin)
    participant DI as DeckyInstaller
    participant CE as CommandExecutor
    participant OS as SteamOS (curl/sh)
    participant GH as GitHub (Decky 安装脚本)

    User->>FE: 进入 Decky 安装页
    FE->>API: call("check_decky_installed")
    API->>BE: check_decky_installed()
    BE->>DI: check_installed()
    DI->>CE: execute("systemctl is-active plugin_loader")
    CE->>OS: systemctl is-active plugin_loader
    OS-->>CE: return_code=0/3
    CE-->>DI: CommandResult
    DI-->>BE: {installed: True/False, version?}
    BE-->>FE: DeckyStatus

    alt 已安装
        FE-->>User: 显示"已安装"状态 + 版本号
    else 未安装
        FE-->>User: 显示"未安装" + 安装按钮
        User->>FE: 点击"安装 Decky Loader"
        FE->>FE: 弹出 ConfirmDialog 确认
        User->>FE: 确认安装
        FE->>FE: 显示 ProgressBar (loading状态)
        FE->>API: call("install_decky")
        API->>BE: install_decky()
        BE->>DI: install()
        DI->>CE: execute_with_sudo(install_script_cmd)
        CE->>OS: curl -L https://github.com/.../prerelease.sh | sh
        OS->>GH: 下载安装脚本
        GH-->>OS: 返回脚本内容
        OS->>OS: 执行安装脚本 (sudo)
        OS-->>CE: return_code=0
        CE-->>DI: CommandResult(success=True)
        DI-->>BE: {success: True, message: "安装成功，请重启"}
        BE-->>FE: OperationResult
        FE-->>User: 显示"安装成功，请重启 Steam Deck"
    end
```

### 4.3 时序图：系统信息采集（P0-3）

```mermaid
sequenceDiagram
    actor User as 用户
    participant FE as 前端 (SystemInfoPage)
    participant Hook as useSystemInfo Hook
    participant API as @decky/api (call)
    participant BE as 后端 (Plugin)
    participant SI as SystemInfoCollector
    participant CE as CommandExecutor
    participant OS as SteamOS

    User->>FE: 进入系统信息页
    FE->>Hook: useSystemInfo() 初始化
    Hook->>Hook: useEffect 启动定时器 (5s)
    loop 每 5 秒
        Hook->>API: call("get_system_info")
        API->>BE: get_system_info()
        BE->>SI: collect()
        par 并行采集
            SI->>CE: execute("lscpu")
            CE->>OS: lscpu
            OS-->>CE: CPU 信息
        and
            SI->>CE: execute("free -m")
            CE->>OS: free -m
            OS-->>CE: 内存信息
        and
            SI->>CE: execute("df -h /")
            CE->>OS: df -h /
            OS-->>CE: 存储信息
        and
            SI->>CE: execute("cat /sys/class/.../capacity")
            CE->>OS: 读取 /sys
            OS-->>CE: 电池信息
        and
            SI->>CE: execute("cat /etc/os-release")
            CE->>OS: cat /etc/os-release
            OS-->>CE: 系统版本
        end
        SI->>SI: 解析并组装 SystemInfo dict
        SI-->>BE: SystemInfo
        BE-->>API: 返回 SystemInfo
        API-->>Hook: SystemInfo
        Hook->>FE: 更新 state → 重渲染卡片
        FE-->>User: 展示最新系统信息卡片
    end
```

> 完整时序图也可在 [sequence-diagram.mermaid](./sequence-diagram.mermaid) 中查看。

---

## 5. 任务列表

### T01: 项目基础设施搭建 [P0]

| 字段 | 内容 |
|------|------|
| **任务ID** | T01 |
| **任务名** | 项目基础设施搭建 |
| **描述** | 搭建 Decky 插件项目骨架：配置文件、构建配置、插件元数据、Python 依赖声明、默认配置、开源协议、项目说明文档。建立完整的目录结构，使后续前后端开发可直接填充业务代码。 |
| **依赖任务** | 无 |
| **优先级** | P0（MVP 必须） |
| **预计文件** | `package.json`, `plugin.json`, `rollup.config.mjs`, `tsconfig.json`, `.gitignore`, `backend/requirements.txt`, `backend/__init__.py`, `backend/core/__init__.py`, `backend/modules/__init__.py`, `defaults/defaults.json`, `README.md`, `LICENSE` |

### T02: 后端命令执行引擎 + 系统信息模块 [P0]

| 字段 | 内容 |
|------|------|
| **任务ID** | T02 |
| **任务名** | 后端核心引擎 + 系统信息采集模块 |
| **描述** | 实现后端核心基础设施：CommandExecutor（统一命令执行引擎，支持超时/日志/错误捕获）、Logger（日志封装）、自定义异常类。同时实现 SystemInfoCollector 模块（采集 CPU/内存/存储/电池/系统版本信息）。在 main.py 中注册 Plugin 类并完成 `_main()` 初始化和方法路由。 |
| **依赖任务** | T01 |
| **优先级** | P0（MVP 必须） |
| **预计文件** | `backend/main.py`, `backend/core/command_executor.py`, `backend/core/logger.py`, `backend/core/exceptions.py`, `backend/modules/system_info.py` |

### T03: 后端功能模块（密码/Decky安装/Steam修复） [P0]

| 字段 | 内容 |
|------|------|
| **任务ID** | T03 |
| **任务名** | 后端功能模块：密码修改 + Decky安装 + Steam修复 |
| **描述** | 实现 3 个 P0 功能的后端模块：PasswordManager（P0-1，通过 `sudo chpasswd` 修改 deck 用户密码，含密码校验）、DeckyInstaller（P0-2，检测安装状态 + 执行官方安装脚本）、SteamRepair（P0-4，清理 Steam htmlcache 缓存）。在 main.py 中注册对应方法。 |
| **依赖任务** | T01, T02 |
| **优先级** | P0（MVP 必须） |
| **预计文件** | `backend/modules/password_manager.py`, `backend/modules/decky_installer.py`, `backend/modules/steam_repair.py`, `backend/main.py`（更新方法注册） |

### T04: 前端全部组件与页面 [P0]

| 字段 | 内容 |
|------|------|
| **任务ID** | T04 |
| **任务名** | 前端框架 + 共享组件 + 全部功能页面 |
| **描述** | 实现完整前端：插件注册入口（index.tsx）、主应用 Tab 导航（App.tsx）、布局组件（Sidebar/PageContainer）、4 个功能页面（SystemInfoPage/PasswordPage/DeckyInstallPage/SteamRepairPage）、4 个共享组件（InfoCard/ConfirmDialog/ProgressBar/StatusBadge）、2 个自定义 Hook（useSystemInfo/useAsyncAction）、类型定义和 API 封装工具。 |
| **依赖任务** | T01, T02 |
| **优先级** | P0（MVP 必须） |
| **预计文件** | `src/index.tsx`, `src/App.tsx`, `src/components/layout/Sidebar.tsx`, `src/components/layout/PageContainer.tsx`, `src/components/pages/SystemInfoPage.tsx`, `src/components/pages/PasswordPage.tsx`, `src/components/pages/DeckyInstallPage.tsx`, `src/components/pages/SteamRepairPage.tsx`, `src/components/shared/InfoCard.tsx`, `src/components/shared/ConfirmDialog.tsx`, `src/components/shared/ProgressBar.tsx`, `src/components/shared/StatusBadge.tsx`, `src/hooks/useSystemInfo.ts`, `src/hooks/useAsyncAction.ts`, `src/types/index.ts`, `src/utils/api.ts`, `src/utils/constants.ts` |

### T05: 安装引导网页 + CI/CD 流水线 [P0]

| 字段 | 内容 |
|------|------|
| **任务ID** | T05 |
| **任务名** | 零命令行安装引导网页 + GitHub Actions CI/CD |
| **描述** | 实现安装引导落地页（3步图文教程 + 下载按钮 + 二维码）、一键安装脚本（检测 Steam Deck 环境 → 下载插件包 → 安装到 Decky 插件目录）、GitHub Actions CI 流水线（自动构建前端 → 打包插件 → 发布到 GitHub Releases）。 |
| **依赖任务** | T01 |
| **优先级** | P0（MVP 必须） |
| **预计文件** | `install-guide/index.html`, `install-guide/style.css`, `install-guide/install.sh`, `.github/workflows/build.yml`, `.vscode/settings.json` |

### 任务依赖图

```mermaid
graph LR
    T01["T01: 项目基础设施<br/>(配置+元数据+依赖)"]
    T02["T02: 后端核心引擎<br/>+ 系统信息模块"]
    T03["T03: 后端功能模块<br/>(密码/Decky/Steam)"]
    T04["T04: 前端全部组件<br/>+ 功能页面"]
    T05["T05: 安装引导网页<br/>+ CI/CD 流水线"]

    T01 --> T02
    T01 --> T04
    T01 --> T05
    T02 --> T03

    style T01 fill:#66c0f4,color:#000
    style T02 fill:#2a475e,color:#fff
    style T03 fill:#2a475e,color:#fff
    style T04 fill:#1b2838,color:#fff
    style T05 fill:#5ba32e,color:#fff
```

### P1/P2 功能规划（后续迭代，不在 MVP 任务中）

| 优先级 | 功能 | 对应模块文件（规划） | 依赖 |
|--------|------|-------------------|------|
| P1-1 | 双系统引导修复 | `backend/modules/boot_repair.py` | T02 |
| P1-2 | 默认启动系统选择 | `backend/modules/boot_manager.py` | P1-1 |
| P1-3 | 系统垃圾清理 | `backend/modules/cleanup_manager.py` | T02 |
| P1-4 | 插件商店管理 | `backend/modules/plugin_store.py` | T02 |
| P1-5 | 操作日志与回滚 | `backend/core/audit_logger.py` | T02 |
| P2-x | 备份恢复/网络诊断/性能切换/多语言 | 各自独立模块 | T02 |

---

## 6. 依赖包列表

### 6.1 Python 依赖 (`backend/requirements.txt`)

| 包名 | 版本 | 用途 |
|------|------|------|
| `decky-loader` | (内置) | Decky 插件后端 API，SteamOS 环境自带，无需 pip 安装 |

> **说明**：Decky 插件后端运行在 Decky 提供的 Python 环境中，`decky` 模块由运行时注入。本项目后端仅使用 Python 标准库（`asyncio`、`subprocess`、`json`、`re`、`os`、`pathlib`），无需额外第三方包。

### 6.2 Node.js 依赖 (`package.json`)

| 包名 | 版本 | 类型 | 用途 |
|------|------|------|------|
| `react` | ^18.2.0 | dependencies | 前端 UI 框架 |
| `@decky/api` | ^1.0.0 | dependencies | Decky RPC 通信（call/fetch） |
| `@decky/ui` | ^1.0.0 | dependencies | Decky 官方 UI 组件库 |
| `react-icons` | ^4.12.0 | dependencies | 图标库 |
| `@decky/frontend-rollup` | ^1.0.0 | devDependencies | Decky Rollup 构建插件 |
| `rollup` | ^4.0.0 | devDependencies | 模块打包工具 |
| `@rollup/plugin-commonjs` | ^25.0.0 | devDependencies | CommonJS 模块支持 |
| `@rollup/plugin-node-resolve` | ^15.0.0 | devDependencies | Node 模块解析 |
| `@rollup/plugin-typescript` | ^11.0.0 | devDependencies | TypeScript 编译 |
| `@rollup/plugin-json` | ^6.0.0 | devDependencies | JSON 导入支持 |
| `@rollup/plugin-replace` | ^5.0.0 | devDependencies | 环境变量替换 |
| `rollup-plugin-import-css` | ^3.3.0 | devDependencies | CSS 导入支持 |
| `typescript` | ^5.3.0 | devDependencies | TypeScript 编译器 |
| `@types/react` | ^18.2.0 | devDependencies | React 类型定义 |
| `tslib` | ^2.6.0 | devDependencies | TypeScript 运行时工具 |
| `shx` | ^0.3.4 | devDependencies | 跨平台 shell 命令 |

### 6.3 系统依赖（运行时环境）

| 依赖 | 来源 | 用途 | 是否预装 |
|------|------|------|---------|
| Python 3.11+ | SteamOS 自带 | 后端运行环境 | ✅ |
| Node.js 18+ | 开发环境 | 前端构建（仅开发时需要） | ❌ 需开发机安装 |
| curl | SteamOS 自带 | Decky 安装脚本下载 | ✅ |
| systemd | SteamOS 自带 | 检查 Decky 服务状态 | ✅ |
| coreutils (df/free/cat/echo) | SteamOS 自带 | 系统信息采集 | ✅ |
| passwd/chpasswd | SteamOS 自带 | 密码修改 | ✅ |

---

## 7. 共享知识（跨文件约定）

### 7.1 命名规范

| 类别 | 规范 | 示例 |
|------|------|------|
| **Python 文件** | snake_case | `password_manager.py` |
| **Python 类** | PascalCase | `PasswordManager` |
| **Python 方法/变量** | snake_case | `change_password` |
| **Python 常量** | UPPER_SNAKE | `INSTALL_URL` |
| **TypeScript 文件** | PascalCase（组件）/ camelCase（工具） | `PasswordPage.tsx` / `api.ts` |
| **TypeScript 组件** | PascalCase | `SystemInfoPage` |
| **TypeScript 变量/函数** | camelCase | `useSystemInfo` |
| **TypeScript 类型/接口** | PascalCase | `SystemInfo` |
| **CSS 类名** | kebab-case | `info-card` |
| **后端 RPC 方法名** | snake_case（Python 原生） | `get_system_info` |

### 7.2 错误处理约定

**后端错误处理**：
- 所有后端方法返回 `dict`，包含 `success` 字段，不抛出异常到前端
- 内部异常通过 `ToolboxError` 封装，在 `Plugin` 方法层捕获并转换为 `OperationResult`
- 错误代码使用大写下划线格式：`PASSWORD_TOO_SHORT`、`COMMAND_TIMEOUT`、`NETWORK_ERROR`

**前端错误处理**：
- `useAsyncAction` Hook 统一管理 loading/error/success 状态
- 错误展示使用友好文案，不暴露技术细节（错误详情仅写入日志）
- 操作类功能（密码/安装/修复）必须有 `ConfirmDialog` 二次确认

**错误代码表**：

| 错误代码 | 含义 | 用户提示 |
|---------|------|---------|
| `PASSWORD_TOO_SHORT` | 密码长度不足 | "密码长度至少需要 4 个字符" |
| `PASSWORD_EMPTY` | 密码为空 | "请输入密码" |
| `COMMAND_TIMEOUT` | 命令执行超时 | "操作超时，请重试" |
| `COMMAND_FAILED` | 命令执行失败 | "操作失败，请查看日志" |
| `NETWORK_ERROR` | 网络错误 | "网络连接失败，请检查网络" |
| `PERMISSION_DENIED` | 权限不足 | "权限不足，无法执行此操作" |
| `DECKY_ALREADY_INSTALLED` | Decky 已安装 | "Decky Loader 已安装" |
| `STEAM_RUNNING` | Steam 进程占用 | "请先关闭 Steam 后再操作" |

### 7.3 日志约定

**后端日志**：
- 使用 `PluginLogger` 封装 `decky.logger`，统一日志接口
- 日志级别：`info`（正常操作流程）、`warning`（可恢复异常）、`error`（操作失败）、`debug`（调试信息）
- **安全约定**：密码等敏感信息**绝对不写入日志**
- 日志格式：`[模块名] 操作描述 → 结果`

```python
# 正确
self.logger.info("[PasswordManager] 修改密码 → 成功")
# 错误（泄露密码）
self.logger.info(f"[PasswordManager] 修改密码为 {password} → 成功")
```

**前端日志**：
- 使用 `console.log/warn/error`（Decky 开发模式下可见）
- 关键操作前后打日志，便于调试

### 7.4 前后端通信数据格式约定

**统一响应格式**：

所有后端方法返回 Python `dict`，Decky 自动序列化为 JSON 传给前端：

```typescript
// 操作类结果（change_password, install_decky, repair_steam_store）
{
  "success": boolean,
  "message": string,        // 面向用户的友好文案
  "error_code": string?,    // 失败时的错误代码
  "error_detail": string?   // 失败时的技术详情（仅日志用）
}

// 查询类结果（get_system_info）
{
  "cpu": { "model": string, "core_count": number, "usage": number, "temperature": number },
  "memory": { "total": number, "used": number, "percentage": number },
  "storage": { "total": number, "used": number, "percentage": number, "device": string },
  "battery": { "percentage": number, "status": string, "health": string },
  "os": { "steamos_version": string, "kernel_version": string, "hostname": string }
}
```

**数值约定**：
- 百分比值：0-100 的整数，不带 `%` 符号
- 存储容量：GB 为单位的浮点数，保留 1 位小数
- 温度：°C 为单位的整数
- 所有字符串使用中文（MVP 阶段）

### 7.5 模块扩展约定

新增功能模块的标准流程：

1. **后端**：
   - 在 `backend/modules/` 新建 `{feature_name}.py`
   - 类继承基础结构，接收 `CommandExecutor` 和 `Logger`
   - 在 `main.py` 的 `Plugin` 类中初始化并暴露 RPC 方法

2. **前端**：
   - 在 `src/components/pages/` 新建 `{FeatureName}Page.tsx`
   - 在 `src/utils/constants.ts` 添加 Tab ID
   - 在 `src/App.tsx` 注册新 Tab
   - 在 `src/types/index.ts` 添加相关类型定义

3. **配置**：
   - 在 `defaults/defaults.json` 添加模块默认配置

---

## 8. 待明确事项

| # | 问题 | 影响范围 | 当前假设 | 建议确认方式 |
|---|------|---------|---------|-------------|
| A1 | **Decky Plugin API 版本**：使用 v1 还是 v2 API？v2 是最新标准但部分旧版 Decky 不支持 | 整体通信架构 | 假设使用 v2（`api_version: 2`），因为新插件推荐使用 v2 | 查阅 Decky 最新文档确认 v2 兼容性 |
| A2 | **sudo 免密可靠性**：Steam Deck 所有版本的 sudoers 配置是否都允许 deck 用户免密 sudo？用户修改过密码后是否影响？ | P0-1, P0-2 权限模型 | 假设 SteamOS 3.4+ 默认配置下 deck 用户有免密 sudo | 在真实 Steam Deck 上验证；考虑 fallback 方案（pkexec） |
| A3 | **Decky 安装脚本 URL**：官方安装脚本的 URL 是否稳定？是否需要镜像/CDN 备用？ | P0-2 安装可靠性 | 假设使用 `https://github.com/SteamDeckHomebrew/decky-installer/releases/latest/download/prerelease.sh` | 确认 Decky 官方推荐安装命令 |
| A4 | **Steam 缓存路径**：不同 SteamOS 版本下 Steam htmlcache 路径是否一致？ | P0-4 路径准确性 | 假设路径为 `~/.local/share/Steam/config/htmlcache/` | 在 SteamOS 3.4/3.5/3.6 上实测确认 |
| A5 | **Decky 插件包格式**：GitHub Actions 构建产物的格式（zip? tar.gz?）和 Decky 插件目录结构要求 | T05 CI/CD | 假设构建产物为标准 Decky 插件目录结构，打包为 zip | 参照 decky-plugin-template 的构建输出 |
| A6 | **前端 UI 组件可用性**：@decky/ui 提供哪些组件？是否有 Dialog/Modal/ProgressBar？ | T04 前端实现 | 假设 @decky/ui 提供基础 Panel/Button 组件，不足部分用自定义组件补充 | 查阅 decky-frontend-lib 源码确认可用组件 |
| A7 | **安装引导网页托管**：GitHub Pages 还是需要单独域名？是否需要中英文双语？ | P0-6 部署 | 假设使用 GitHub Pages（`username.github.io/SteamdeckAPP`），MVP 仅中文 | 与主理人确认托管方案 |
| A8 | **install.sh 执行环境**：用户在桌面模式的终端运行 install.sh，还是通过桌面文件双击运行？ | P0-6 安装体验 | 假设用户在桌面模式终端执行 `sh install.sh`，脚本自带环境检测 | 确认目标用户的技术水平是否适合终端操作 |

---

> 本文档由架构师高见远（Gao）撰写，供工程师团队实施参考。Mermaid 图表可在 [class-diagram.mermaid](./class-diagram.mermaid) 和 [sequence-diagram.mermaid](./sequence-diagram.mermaid) 中查看独立文件。
