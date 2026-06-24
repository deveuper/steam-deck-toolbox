/**
 * InfoCard — 可复用信息卡片组件
 *
 * 用于系统信息页展示 CPU/内存/存储/电池等信息卡片。
 * Steam 风格深色主题，圆角卡片设计。
 */

import { CSSProperties, ReactNode } from 'react';

import { COLORS } from '../../utils/constants';

export interface InfoCardProps {
  /** 卡片标题 */
  title: string;
  /** 卡片图标（emoji 或 React 节点） */
  icon?: ReactNode;
  /** 主要内容 */
  children: ReactNode;
  /** 自定义样式 */
  style?: CSSProperties;
}

/** 信息卡片容器样式 */
const cardStyle: CSSProperties = {
  backgroundColor: COLORS.cardBackground,
  borderRadius: '12px',
  padding: '16px',
  margin: '6px',
  flex: '1 1 200px',
  minWidth: '200px',
  border: `1px solid ${COLORS.border}`,
};

/** 标题行样式 */
const titleStyle: CSSProperties = {
  display: 'flex',
  alignItems: 'center',
  gap: '8px',
  fontSize: '14px',
  color: COLORS.textSecondary,
  marginBottom: '12px',
  fontWeight: 600,
};

/** 内容区样式 */
const contentStyle: CSSProperties = {
  fontSize: '16px',
  color: COLORS.textPrimary,
};

/**
 * 信息卡片组件。
 *
 * @example
 * <InfoCard title="CPU" icon="🔲">
 *   <div>使用率: 45%</div>
 *   <div>温度: 55°C</div>
 * </InfoCard>
 */
export function InfoCard({ title, icon, children, style }: InfoCardProps) {
  return (
    <div style={{ ...cardStyle, ...style }}>
      <div style={titleStyle}>
        {icon && <span>{icon}</span>}
        <span>{title}</span>
      </div>
      <div style={contentStyle}>{children}</div>
    </div>
  );
}
