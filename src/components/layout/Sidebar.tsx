/**
 * Sidebar — 左侧导航栏
 *
 * 展示 Tab 导航按钮，点击切换页面。
 * Steam 风格深色主题，选中态高亮。
 */

import { CSSProperties } from 'react';

import { TabId } from '../../types';
import { COLORS, TABS } from '../../utils/constants';

export interface SidebarProps {
  /** 当前选中的 Tab ID */
  activeTab: TabId;
  /** Tab 切换回调 */
  onTabChange: (tab: TabId) => void;
}

/** 侧边栏容器样式 */
const sidebarStyle: CSSProperties = {
  width: '180px',
  flexShrink: 0,
  display: 'flex',
  flexDirection: 'column',
  gap: '4px',
  padding: '12px 8px',
  backgroundColor: COLORS.background,
  borderRight: `1px solid ${COLORS.border}`,
  height: '100%',
};

/** 导航按钮基础样式 */
const navButtonBase: CSSProperties = {
  display: 'flex',
  alignItems: 'center',
  gap: '10px',
  padding: '10px 12px',
  borderRadius: '8px',
  fontSize: '15px',
  cursor: 'pointer',
  border: 'none',
  textAlign: 'left',
  transition: 'background-color 0.2s',
  width: '100%',
};

/** 插件标题样式 */
const titleStyle: CSSProperties = {
  fontSize: '16px',
  fontWeight: 700,
  color: COLORS.accent,
  padding: '8px 12px 16px',
  borderBottom: `1px solid ${COLORS.border}`,
  marginBottom: '8px',
};

/**
 * 左侧导航栏组件。
 *
 * @example
 * <Sidebar activeTab="system_info" onTabChange={setActiveTab} />
 */
export function Sidebar({ activeTab, onTabChange }: SidebarProps) {
  return (
    <div style={sidebarStyle}>
      <div style={titleStyle}>🔧 工具箱</div>
      {TABS.map((tab) => {
        const isActive = tab.id === activeTab;
        return (
          <button
            key={tab.id}
            style={{
              ...navButtonBase,
              backgroundColor: isActive ? COLORS.cardBackground : 'transparent',
              color: isActive ? COLORS.accent : COLORS.textSecondary,
              fontWeight: isActive ? 600 : 400,
            }}
            onClick={() => onTabChange(tab.id)}
          >
            <span style={{ fontSize: '18px' }}>{tab.icon}</span>
            <span>{tab.label}</span>
          </button>
        );
      })}
    </div>
  );
}
