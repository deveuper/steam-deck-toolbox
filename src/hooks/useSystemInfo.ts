/**
 * useSystemInfo — 系统信息轮询 Hook
 *
 * 自动每 5 秒采集一次系统信息，管理 loading/error 状态。
 * 支持手动刷新和停止轮询。
 */

import { useCallback, useEffect, useRef, useState } from 'react';

import { SystemInfo } from '../types';
import { getSystemInfo } from '../utils/api';
import { REFRESH_INTERVAL_MS } from '../utils/constants';

/** useSystemInfo Hook 的返回值 */
export interface UseSystemInfoResult {
  /** 系统信息数据 */
  data: SystemInfo | null;
  /** 是否正在加载 */
  loading: boolean;
  /** 错误信息 */
  error: string | null;
  /** 手动刷新 */
  refresh: () => void;
}

/**
 * 系统信息轮询 Hook。
 *
 * 挂载时立即采集一次，之后每 5 秒自动刷新。
 * 组件卸载时自动清理定时器。
 *
 * @returns 系统信息数据、加载状态和手动刷新方法
 */
export function useSystemInfo(): UseSystemInfoResult {
  const [data, setData] = useState<SystemInfo | null>(null);
  const [loading, setLoading] = useState<boolean>(true);
  const [error, setError] = useState<string | null>(null);
  const timerRef = useRef<ReturnType<typeof setTimeout> | null>(null);
  const mountedRef = useRef(true);

  /** 采集系统信息 */
  const fetchInfo = useCallback(async () => {
    try {
      const info = await getSystemInfo();
      if (mountedRef.current) {
        setData(info);
        setError(null);
        setLoading(false);
      }
    } catch (err) {
      if (mountedRef.current) {
        const message = err instanceof Error ? err.message : '系统信息获取失败';
        setError(message);
        setLoading(false);
      }
    }
  }, []);

  /** 手动刷新 */
  const refresh = useCallback(() => {
    setLoading(true);
    fetchInfo();
  }, [fetchInfo]);

  useEffect(() => {
    mountedRef.current = true;

    // 立即采集一次
    fetchInfo();

    // 启动定时轮询
    const startPolling = () => {
      timerRef.current = setTimeout(async () => {
        await fetchInfo();
        if (mountedRef.current) {
          startPolling();
        }
      }, REFRESH_INTERVAL_MS);
    };
    startPolling();

    // 清理：停止轮询
    return () => {
      mountedRef.current = false;
      if (timerRef.current) {
        clearTimeout(timerRef.current);
        timerRef.current = null;
      }
    };
  }, [fetchInfo]);

  return { data, loading, error, refresh };
}
