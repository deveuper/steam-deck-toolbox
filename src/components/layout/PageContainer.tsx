/**
 * PageContainer — 页面容器包装器
 *
 * 为每个功能页面提供统一的标题 + 内容区布局。
 */

import { CSSProperties, ReactNode } from 'react';

import { COLORS } from '../../utils/constants';

export interface PageContainerProps {
  /** 页面标题 */
  title: string;
  /** 页面副标题/说明 */
  subtitle?: string;
  /** 页面内容 */
  children: ReactNode;
}

/** 容器样式 */
const containerStyle: CSSProperties = {
  flex: 1,
  padding: '20px',
  overflowY: 'auto',
  height: '100%',
};

/** 标题样式 */
const titleStyle: CSSProperties = {
  fontSize: '22px',
  fontWeight: 700,
  color: COLORS.textPrimary,
  marginBottom: '4px',
};

/** 副标题样式 */
const subtitleStyle: CSSProperties = {
  fontSize: '14px',
  color: COLORS.textSecondary,
  marginBottom: '20px',
  lineHeight: '1.6',
};

/** 内容区样式 */
const contentStyle: CSSProperties = {
  display: 'flex',
  flexDirection: 'column',
  gap: '12px',
};

/**
 * 页面容器组件。
 *
 * @example
 * <PageContainer title="修改密码" subtitle="建议修改默认密码">
 *   <PasswordForm />
 * </PageContainer>
 */
export function PageContainer({ title, subtitle, children }: PageContainerProps) {
  return (
    <div style={containerStyle}>
      <h1 style={titleStyle}>{title}</h1>
      {subtitle && <p style={subtitleStyle}>{subtitle}</p>}
      <div style={contentStyle}>{children}</div>
    </div>
  );
}
