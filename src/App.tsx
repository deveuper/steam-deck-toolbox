/**
 * App — 主应用组件
 *
 * 管理左侧导航栏和右侧内容区的 Tab 切换。
 * 默认展示系统信息页。
 */

import { CSSProperties, useState } from 'react';

import { TabId } from './types';
import { COLORS } from './utils/constants';
import { Sidebar } from './components/layout/Sidebar';
import { SystemInfoPage } from './components/pages/SystemInfoPage';
import { PasswordPage } from './components/pages/PasswordPage';
import { DeckyInstallPage } from './components/pages/DeckyInstallPage';
import { SteamRepairPage } from './components/pages/SteamRepairPage';

/** 根容器样式 */
const rootStyle: CSSProperties = {
  display: 'flex',
  height: '100%',
  backgroundColor: COLORS.background,
  color: COLORS.textPrimary,
  fontFamily: '"Motiva Sans", Arial, Helvetica, sans-serif',
};

/** 主内容区样式 */
const mainStyle: CSSProperties = {
  flex: 1,
  display: 'flex',
  flexDirection: 'column',
  overflow: 'hidden',
};

/**
 * 根据 Tab ID 渲染对应页面
 */
function renderPage(tab: TabId) {
  switch (tab) {
    case 'system_info':
      return <SystemInfoPage />;
    case 'password':
      return <PasswordPage />;
    case 'decky_install':
      return <DeckyInstallPage />;
    case 'steam_repair':
      return <SteamRepairPage />;
    default:
      return <SystemInfoPage />;
  }
}

/**
 * 主应用组件。
 *
 * 管理当前激活的 Tab，渲染侧边栏和对应页面。
 */
export function App() {
  const [activeTab, setActiveTab] = useState<TabId>('system_info');

  return (
    <div style={rootStyle}>
      <Sidebar activeTab={activeTab} onTabChange={setActiveTab} />
      <div style={mainStyle}>{renderPage(activeTab)}</div>
    </div>
  );
}

export default App;
