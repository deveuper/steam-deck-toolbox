/**
 * StatusBadge — 状态徽章组件
 *
 * 用于展示操作结果状态或安装状态。
 * 支持 success/error/warning/idle 四种状态。
 */

import { CSSProperties } from 'react';

import { COLORS } from '../../utils/constants';

export type BadgeStatus = 'success' | 'error' | 'warning' | 'idle';

export interface StatusBadgeProps {
  /** 徽章状态 */
  status: BadgeStatus;
  /** 显示文字 */
  text: string;
}

/** 状态 → 颜色映射 */
const statusColors: Record<BadgeStatus, string> = {
  success: COLORS.success,
  error: COLORS.error,
  warning: COLORS.warning,
  idle: COLORS.textSecondary,
};

/** 状态 → 图标映射 */
const statusIcons: Record<BadgeStatus, string> = {
  success: '✓',
  error: '✕',
  warning: '⚠',
  idle: '○',
};

/** 徽章基础样式 */
const badgeStyle: CSSProperties = {
  display: 'inline-flex',
  alignItems: 'center',
  gap: '6px',
  padding: '4px 12px',
  borderRadius: '16px',
  fontSize: '13px',
  fontWeight: 600,
};

/**
 * 状态徽章组件。
 *
 * @example
 * <StatusBadge status="success" text="密码修改成功" />
 * <StatusBadge status="error" text="安装失败" />
 */
export function StatusBadge({ status, text }: StatusBadgeProps) {
  const color = statusColors[status];
  const icon = statusIcons[status];

  return (
    <span
      style={{
        ...badgeStyle,
        backgroundColor: `${color}22`,
        color: color,
        border: `1px solid ${color}44`,
      }}
    >
      <span>{icon}</span>
      <span>{text}</span>
    </span>
  );
}
