/**
 * 后端 API 调用封装
 *
 * 封装 @decky/api 的 call 方法，为每个 RPC 方法提供类型安全的调用接口。
 * 前端组件通过此模块调用后端，不直接使用 call。
 */

import { call } from '@decky/api';

import { DeckyStatus, OperationResult, SystemInfo } from '../types';

/**
 * P0-3: 采集系统信息
 * @returns SystemInfo 对象，包含 CPU/内存/存储/电池/系统版本
 */
export async function getSystemInfo(): Promise<SystemInfo> {
  return call<SystemInfo>('get_system_info');
}

/**
 * P0-1: 修改 deck 用户密码
 * @param newPassword 新密码
 * @returns 操作结果
 */
export async function changePassword(newPassword: string): Promise<OperationResult> {
  return call<OperationResult>('change_password', newPassword);
}

/**
 * P0-2: 检查 Decky Loader 安装状态
 * @returns 安装状态
 */
export async function checkDeckyInstalled(): Promise<DeckyStatus> {
  return call<DeckyStatus>('check_decky_installed');
}

/**
 * P0-2: 安装 Decky Loader
 * @returns 操作结果
 */
export async function installDecky(): Promise<OperationResult> {
  return call<OperationResult>('install_decky');
}

/**
 * P0-4: 修复 Steam 商店（清理缓存）
 * @returns 操作结果
 */
export async function repairSteamStore(): Promise<OperationResult> {
  return call<OperationResult>('repair_steam_store');
}
