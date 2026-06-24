/**
 * 共享 TypeScript 类型定义
 *
 * 定义前后端通信的数据结构，与后端 Python dict 结构一一对应。
 */

/** CPU 信息 */
export interface CpuInfo {
  /** CPU 型号，如 "AMD Custom APU 0405" */
  model: string;
  /** 核心数 */
  core_count: number;
  /** 使用率 (%)，0-100 */
  usage: number;
  /** 温度 (°C) */
  temperature: number;
}

/** 内存信息 */
export interface MemoryInfo {
  /** 总量 (GB) */
  total: number;
  /** 已用 (GB) */
  used: number;
  /** 使用率 (%)，0-100 */
  percentage: number;
}

/** 存储信息 */
export interface StorageInfo {
  /** 总量 (GB) */
  total: number;
  /** 已用 (GB) */
  used: number;
  /** 使用率 (%)，0-100 */
  percentage: number;
  /** 设备路径，如 "/dev/nvme0n1p8" */
  device: string;
}

/** 电池信息 */
export interface BatteryInfo {
  /** 电量 (%)，0-100 */
  percentage: number;
  /** 状态："充电中" | "放电中" | "已充满" | "未知" */
  status: string;
  /** 健康状态 */
  health: string;
}

/** 操作系统信息 */
export interface OsInfo {
  /** SteamOS 版本，如 "3.5.7" */
  steamos_version: string;
  /** 内核版本，如 "6.1.52-valve16" */
  kernel_version: string;
  /** 主机名 */
  hostname: string;
}

/** 完整系统信息（后端 get_system_info 返回） */
export interface SystemInfo {
  cpu: CpuInfo;
  memory: MemoryInfo;
  storage: StorageInfo;
  battery: BatteryInfo;
  os: OsInfo;
}

/** 操作结果（后端 change_password / install_decky / repair_steam_store 返回） */
export interface OperationResult {
  /** 是否成功 */
  success: boolean;
  /** 面向用户的友好文案 */
  message: string;
  /** 错误代码（失败时存在） */
  error_code?: string;
  /** 错误详情（失败时存在，仅日志用） */
  error_detail?: string;
}

/** Decky 安装状态（后端 check_decky_installed 返回） */
export interface DeckyStatus {
  /** 是否已安装 */
  installed: boolean;
  /** 已安装版本号（已安装时存在） */
  version?: string;
}

/** Tab 页面标识 */
export type TabId = 'system_info' | 'password' | 'decky_install' | 'steam_repair';

/** 异步操作状态 */
export type AsyncStatus = 'idle' | 'loading' | 'success' | 'error';
