/**
 * useAsyncAction — 异步操作状态管理 Hook
 *
 * 统一管理异步操作的 loading/error/success 状态，
 * 适用于密码修改、Decky 安装、Steam 修复等一次性操作。
 */

import { useCallback, useEffect, useRef, useState } from 'react';

import { AsyncStatus } from '../types';

/** 异步操作 Hook 的返回值 */
export interface UseAsyncResult<T> {
  /** 当前状态 */
  status: AsyncStatus;
  /** 操作返回的数据 */
  data: T | null;
  /** 错误信息（失败时存在） */
  error: string | null;
  /** 执行异步操作 */
  execute: () => Promise<T | null>;
  /** 重置状态 */
  reset: () => void;
}

/**
 * 管理异步操作状态的 Hook。
 *
 * @param asyncFn 异步函数
 * @returns 状态、数据和执行方法
 *
 * @example
 * const { status, error, execute } = useAsyncAction(() => changePassword(pwd));
 * await execute();
 */
export function useAsyncAction<T>(asyncFn: () => Promise<T>): UseAsyncResult<T> {
  const [status, setStatus] = useState<AsyncStatus>('idle');
  const [data, setData] = useState<T | null>(null);
  const [error, setError] = useState<string | null>(null);
  const mountedRef = useRef(true);

  // 组件卸载时标记为已卸载，防止异步回调更新已卸载组件的状态
  useEffect(() => {
    mountedRef.current = true;
    return () => {
      mountedRef.current = false;
    };
  }, []);

  const execute = useCallback(async (): Promise<T | null> => {
    setStatus('loading');
    setError(null);

    try {
      const result = await asyncFn();
      if (mountedRef.current) {
        setData(result);
        setStatus('success');
      }
      return result;
    } catch (err) {
      if (mountedRef.current) {
        const message = err instanceof Error ? err.message : '操作失败';
        setError(message);
        setStatus('error');
      }
      return null;
    }
  }, [asyncFn]);

  const reset = useCallback(() => {
    setStatus('idle');
    setData(null);
    setError(null);
  }, []);

  return { status, data, error, execute, reset };
}
