/**
 * 常量定义 — Tab ID、刷新间隔、错误提示文案等
 */

import { TabId } from '../types';

/** 系统信息刷新间隔（毫秒），5 秒 */
export const REFRESH_INTERVAL_MS = 5000;

/** 密码最小长度 */
export const MIN_PASSWORD_LENGTH = 4;

/** Tab 配置列表 */
export interface TabConfig {
  id: TabId;
  label: string;
  icon: string;
}

/** 全部 Tab 配置 */
export const TABS: TabConfig[] = [
  { id: 'system_info', label: '系统信息', icon: '📊' },
  { id: 'password', label: '密码修改', icon: '🔑' },
  { id: 'decky_install', label: 'Decky 安装', icon: '📦' },
  { id: 'steam_repair', label: 'Steam 修复', icon: '🛒' },
];

/** 错误代码 → 用户提示文案映射表 */
export const ERROR_MESSAGES: Record<string, string> = {
  PASSWORD_TOO_SHORT: '密码长度至少需要 4 个字符',
  PASSWORD_EMPTY: '请输入密码',
  COMMAND_TIMEOUT: '操作超时，请重试',
  COMMAND_FAILED: '操作失败，请查看日志',
  NETWORK_ERROR: '网络连接失败，请检查网络',
  PERMISSION_DENIED: '权限不足，无法执行此操作',
  DECKY_ALREADY_INSTALLED: 'Decky Loader 已安装',
  STEAM_RUNNING: '请先关闭 Steam 后再操作',
};

/** Steam 风格主题色 */
export const COLORS = {
  /** 深蓝背景 */
  background: '#1b2838',
  /** 卡片背景 */
  cardBackground: '#2a475e',
  /** 浅蓝强调色 */
  accent: '#66c0f4',
  /** 主文字 */
  textPrimary: '#ffffff',
  /** 次要文字 */
  textSecondary: '#c7d5e0',
  /** 成功色 */
  success: '#5ba32e',
  /** 警告色 */
  warning: '#b8860b',
  /** 错误色 */
  error: '#d94126',
  /** 边框色 */
  border: '#3b5a7a',
} as const;
