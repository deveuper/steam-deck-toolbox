/**
 * ProgressBar — 进度条组件
 *
 * 用于 Decky 安装和 Steam 修复过程中的进度展示。
 * 支持百分比模式和不确定模式（loading 动画）。
 */

import { CSSProperties } from 'react';

import { COLORS } from '../../utils/constants';

export interface ProgressBarProps {
  /** 进度百分比（0-100），不传则显示不确定模式 */
  value?: number;
  /** 是否处于加载中状态 */
  loading?: boolean;
  /** 状态文字 */
  label?: string;
}

/** 容器样式 */
const containerStyle: CSSProperties = {
  width: '100%',
  margin: '8px 0',
};

/** 轨道样式 */
const trackStyle: CSSProperties = {
  width: '100%',
  height: '8px',
  backgroundColor: COLORS.background,
  borderRadius: '4px',
  overflow: 'hidden',
};

/** 填充样式 */
const fillStyle: CSSProperties = {
  height: '100%',
  borderRadius: '4px',
  transition: 'width 0.3s ease',
};

/** 不确定模式动画样式 */
const indeterminateStyle: CSSProperties = {
  ...fillStyle,
  width: '40%',
  backgroundColor: COLORS.accent,
  animation: 'progress-indeterminate 1.5s ease-in-out infinite',
};

/** 标签样式 */
const labelStyle: CSSProperties = {
  fontSize: '13px',
  color: COLORS.textSecondary,
  marginTop: '6px',
  textAlign: 'center',
};

/**
 * 进度条组件。
 *
 * @example
 * // 百分比模式
 * <ProgressBar value={65} label="安装中..." />
 *
 * // 不确定模式
 * <ProgressBar loading label="正在下载安装脚本..." />
 */
export function ProgressBar({ value, loading = false, label }: ProgressBarProps) {
  // 计算填充宽度和颜色
  let fillWidth = '0%';
  let fillColor = COLORS.accent;

  if (loading) {
    // 不确定模式
    return (
      <div style={containerStyle}>
        <div style={trackStyle}>
          <div style={indeterminateStyle} />
        </div>
        {label && <div style={labelStyle}>{label}</div>}
        <style>{`
          @keyframes progress-indeterminate {
            0% { margin-left: -40%; }
            100% { margin-left: 100%; }
          }
        `}</style>
      </div>
    );
  }

  if (typeof value === 'number') {
    const clamped = Math.max(0, Math.min(100, value));
    fillWidth = `${clamped}%`;
    if (clamped >= 100) {
      fillColor = COLORS.success;
    } else if (clamped >= 70) {
      fillColor = COLORS.warning;
    }
  }

  return (
    <div style={containerStyle}>
      <div style={trackStyle}>
        <div
          style={{
            ...fillStyle,
            width: fillWidth,
            backgroundColor: fillColor,
          }}
        />
      </div>
      {label && (
        <div style={labelStyle}>
          {label}
          {typeof value === 'number' && ` (${value}%)`}
        </div>
      )}
    </div>
  );
}
