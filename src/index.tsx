/**
 * 插件注册入口 — Decky Loader 插件挂载点
 *
 * 使用 definePlugin 注册插件，设置名称、图标和主视图。
 */

import { definePlugin } from '@decky/api';
import { FaWrench } from 'react-icons/fa';

import App from './App';

export default definePlugin(() => {
  return {
    // 插件名称（显示在 Decky 插件列表中）
    name: 'Steam Deck 工具箱',
    // 主视图组件
    content: <App />,
    // 插件图标（显示在 Decky 侧边栏）
    icon: <FaWrench />,
    // 插件卸载时清理
    onDismount() {
      console.log('[Toolbox] 插件已卸载');
    },
  };
});
