/**
 * DeckyInstallPage — Decky Loader 安装页面
 *
 * 检测安装状态 → 未安装时显示安装按钮 → 二次确认 → 执行安装 → 显示进度和结果。
 */

import { CSSProperties, useEffect, useState } from 'react';

import { useAsyncAction } from '../../hooks/useAsyncAction';
import { DeckyStatus } from '../../types';
import { COLORS, ERROR_MESSAGES } from '../../utils/constants';
import { checkDeckyInstalled, installDecky } from '../../utils/api';
import { PageContainer } from '../layout/PageContainer';
import { ConfirmDialog } from '../shared/ConfirmDialog';
import { ProgressBar } from '../shared/ProgressBar';
import { StatusBadge } from '../shared/StatusBadge';

/** 状态卡片样式 */
const statusCardStyle: CSSProperties = {
  backgroundColor: COLORS.cardBackground,
  borderRadius: '12px',
  padding: '24px',
  margin: '6px',
  border: `1px solid ${COLORS.border}`,
  textAlign: 'center',
};

/** 安装按钮样式 */
const installButtonStyle: CSSProperties = {
  padding: '14px 40px',
  borderRadius: '8px',
  backgroundColor: COLORS.success,
  color: '#ffffff',
  fontSize: '16px',
  fontWeight: 600,
  border: 'none',
  cursor: 'pointer',
  marginTop: '16px',
};

/** 禁用按钮样式 */
const disabledButtonStyle: CSSProperties = {
  ...installButtonStyle,
  backgroundColor: COLORS.cardBackground,
  color: COLORS.textSecondary,
  cursor: 'not-allowed',
  opacity: 0.6,
};

/** 提示信息样式 */
const infoStyle: CSSProperties = {
  fontSize: '14px',
  color: COLORS.textSecondary,
  lineHeight: '1.6',
  marginTop: '12px',
};

/**
 * Decky 安装页面组件。
 */
export function DeckyInstallPage() {
  const [deckyStatus, setDeckyStatus] = useState<DeckyStatus | null>(null);
  const [statusLoading, setStatusLoading] = useState(true);
  const [showConfirm, setShowConfirm] = useState(false);

  // 安装操作
  const { status: installStatus, data: installResult, error: installError, execute: executeInstall } =
    useAsyncAction(() => installDecky());

  const isInstalling = installStatus === 'loading';
  const isInstallSuccess = installStatus === 'success' && installResult?.success;
  const isInstallError = installStatus === 'error' || (installStatus === 'success' && !installResult?.success);

  /** 检查安装状态 */
  const checkStatus = async () => {
    setStatusLoading(true);
    try {
      const result = await checkDeckyInstalled();
      setDeckyStatus(result);
    } catch {
      setDeckyStatus({ installed: false });
    } finally {
      setStatusLoading(false);
    }
  };

  // 页面加载时检查状态
  useEffect(() => {
    checkStatus();
  }, []);

  /** 点击安装按钮 */
  const handleInstallClick = () => {
    setShowConfirm(true);
  };

  /** 确认安装 */
  const handleConfirmInstall = async () => {
    setShowConfirm(false);
    await executeInstall();
  };

  /** 取消安装 */
  const handleCancelInstall = () => {
    setShowConfirm(false);
  };

  /** 获取错误提示文案 */
  const getErrorMessage = (): string => {
    if (installError) return installError;
    if (installResult?.error_code) {
      return ERROR_MESSAGES[installResult.error_code] || installResult.message;
    }
    return '安装失败';
  };

  return (
    <PageContainer
      title="Decky Loader 安装"
      subtitle="Decky Loader 是 Steam Deck 插件系统，安装后可像装 App 一样添加各种增强功能"
    >
      <div style={statusCardStyle}>
        {/* 状态检测中 */}
        {statusLoading && (
          <div style={{ color: COLORS.textSecondary }}>
            正在检测 Decky Loader 安装状态...
          </div>
        )}

        {/* 已安装 */}
        {!statusLoading && deckyStatus?.installed && (
          <div>
            <StatusBadge status="success" text="已安装" />
            <div style={infoStyle}>
              Decky Loader 已安装并运行中
              {deckyStatus.version && deckyStatus.version !== '未知' && (
                <span> · 版本: {deckyStatus.version}</span>
              )}
            </div>
          </div>
        )}

        {/* 未安装 */}
        {!statusLoading && !deckyStatus?.installed && (
          <div>
            <StatusBadge status="idle" text="未安装" />
            <div style={infoStyle}>
              点击下方按钮一键安装 Decky Loader，安装完成后需要重启 Steam Deck
            </div>
            <button
              style={isInstalling ? disabledButtonStyle : installButtonStyle}
              onClick={handleInstallClick}
              disabled={isInstalling}
            >
              {isInstalling ? '安装中...' : '📦 安装 Decky Loader'}
            </button>
          </div>
        )}

        {/* 安装进度 */}
        {isInstalling && (
          <div style={{ marginTop: '16px' }}>
            <ProgressBar loading label="正在下载并执行安装脚本..." />
          </div>
        )}

        {/* 安装成功 */}
        {isInstallSuccess && installResult && (
          <div style={{ marginTop: '16px' }}>
            <StatusBadge status="success" text="安装成功" />
            <div style={infoStyle}>
              {installResult.message}
            </div>
          </div>
        )}

        {/* 安装失败 */}
        {isInstallError && (
          <div style={{ marginTop: '16px' }}>
            <StatusBadge status="error" text="安装失败" />
            <div style={infoStyle}>{getErrorMessage()}</div>
            <button
              style={{
                ...installButtonStyle,
                backgroundColor: COLORS.cardBackground,
                color: COLORS.accent,
                border: `1px solid ${COLORS.border}`,
              }}
              onClick={checkStatus}
            >
              重新检测
            </button>
          </div>
        )}
      </div>

      {/* 二次确认对话框 */}
      <ConfirmDialog
        open={showConfirm}
        title="确认安装 Decky Loader"
        message="将下载并执行 Decky Loader 官方安装脚本。安装过程中请保持网络连接，安装完成后需要重启 Steam Deck。"
        confirmText="确认安装"
        cancelText="取消"
        onConfirm={handleConfirmInstall}
        onCancel={handleCancelInstall}
      />
    </PageContainer>
  );
}
