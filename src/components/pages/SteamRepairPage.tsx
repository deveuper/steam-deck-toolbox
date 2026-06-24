/**
 * SteamRepairPage — Steam 商店修复页面
 *
 * 二次确认 → 执行缓存清理 → 显示进度和结果。
 * 提示用户操作前关闭 Steam。
 */

import { CSSProperties, useState } from 'react';

import { useAsyncAction } from '../../hooks/useAsyncAction';
import { COLORS, ERROR_MESSAGES } from '../../utils/constants';
import { repairSteamStore } from '../../utils/api';
import { PageContainer } from '../layout/PageContainer';
import { ConfirmDialog } from '../shared/ConfirmDialog';
import { ProgressBar } from '../shared/ProgressBar';
import { StatusBadge } from '../shared/StatusBadge';

/** 说明卡片样式 */
const infoCardStyle: CSSProperties = {
  backgroundColor: COLORS.cardBackground,
  borderRadius: '12px',
  padding: '24px',
  margin: '6px',
  border: `1px solid ${COLORS.border}`,
};

/** 修复按钮样式 */
const repairButtonStyle: CSSProperties = {
  padding: '14px 40px',
  borderRadius: '8px',
  backgroundColor: COLORS.accent,
  color: COLORS.background,
  fontSize: '16px',
  fontWeight: 700,
  border: 'none',
  cursor: 'pointer',
  marginTop: '16px',
};

/** 禁用按钮样式 */
const disabledButtonStyle: CSSProperties = {
  ...repairButtonStyle,
  backgroundColor: COLORS.cardBackground,
  color: COLORS.textSecondary,
  cursor: 'not-allowed',
  opacity: 0.6,
};

/** 问题说明样式 */
const problemStyle: CSSProperties = {
  fontSize: '15px',
  color: COLORS.textPrimary,
  marginBottom: '8px',
  fontWeight: 600,
};

/** 详情说明样式 */
const detailStyle: CSSProperties = {
  fontSize: '14px',
  color: COLORS.textSecondary,
  lineHeight: '1.6',
};

/** 警告提示样式 */
const warningStyle: CSSProperties = {
  fontSize: '13px',
  color: COLORS.warning,
  marginTop: '12px',
  padding: '8px 12px',
  backgroundColor: `${COLORS.warning}22`,
  borderRadius: '6px',
  border: `1px solid ${COLORS.warning}44`,
};

/**
 * Steam 修复页面组件。
 */
export function SteamRepairPage() {
  const [showConfirm, setShowConfirm] = useState(false);

  // 修复操作
  const { status, data: result, error, execute } = useAsyncAction(() =>
    repairSteamStore()
  );

  const isRepairing = status === 'loading';
  const isSuccess = status === 'success' && result?.success;
  const isError = status === 'error' || (status === 'success' && !result?.success);

  /** 点击修复按钮 */
  const handleRepairClick = () => {
    setShowConfirm(true);
  };

  /** 确认修复 */
  const handleConfirmRepair = async () => {
    setShowConfirm(false);
    await execute();
  };

  /** 取消修复 */
  const handleCancelRepair = () => {
    setShowConfirm(false);
  };

  /** 获取错误提示文案 */
  const getErrorMessage = (): string => {
    if (error) return error;
    if (result?.error_code) {
      return ERROR_MESSAGES[result.error_code] || result.message;
    }
    return '修复失败';
  };

  return (
    <PageContainer
      title="Steam 商店修复"
      subtitle="Steam 商店页面加载异常？缓存错乱？一键清理缓存即可修复"
    >
      <div style={infoCardStyle}>
        <div style={problemStyle}>🛒 Steam 商店加载异常？</div>
        <div style={detailStyle}>
          本功能通过清理 Steam HTML 缓存来修复商店页面加载异常、白屏等问题。
          清理缓存是安全操作，不会影响您的游戏和存档数据。
        </div>

        {/* 警告提示 */}
        <div style={warningStyle}>
          ⚠️ 操作前请先完全关闭 Steam，否则可能导致修复失败
        </div>

        {/* 修复按钮 */}
        <button
          style={isRepairing ? disabledButtonStyle : repairButtonStyle}
          onClick={handleRepairClick}
          disabled={isRepairing}
        >
          {isRepairing ? '正在修复...' : '🔧 一键修复'}
        </button>

        {/* 修复进度 */}
        {isRepairing && (
          <div style={{ marginTop: '16px' }}>
            <ProgressBar loading label="正在清理 Steam 缓存..." />
          </div>
        )}

        {/* 修复成功 */}
        {isSuccess && result && (
          <div style={{ marginTop: '16px' }}>
            <StatusBadge status="success" text="修复成功" />
            <div style={{ ...detailStyle, marginTop: '8px' }}>
              {result.message}
            </div>
          </div>
        )}

        {/* 修复失败 */}
        {isError && (
          <div style={{ marginTop: '16px' }}>
            <StatusBadge status="error" text="修复失败" />
            <div style={{ ...detailStyle, marginTop: '8px' }}>
              {getErrorMessage()}
            </div>
            <button
              style={{
                ...repairButtonStyle,
                backgroundColor: COLORS.cardBackground,
                color: COLORS.accent,
                border: `1px solid ${COLORS.border}`,
              }}
              onClick={handleRepairClick}
              disabled={isRepairing}
            >
              重新修复
            </button>
          </div>
        )}
      </div>

      {/* 二次确认对话框 */}
      <ConfirmDialog
        open={showConfirm}
        title="确认修复 Steam 商店"
        message="将清理 Steam HTML 缓存文件。请确保已关闭 Steam，否则操作将失败。修复完成后需要重新启动 Steam。"
        confirmText="确认修复"
        cancelText="取消"
        onConfirm={handleConfirmRepair}
        onCancel={handleCancelRepair}
      />
    </PageContainer>
  );
}
