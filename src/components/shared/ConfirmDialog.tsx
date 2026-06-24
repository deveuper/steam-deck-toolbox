/**
 * ConfirmDialog — 确认对话框组件
 *
 * 用于操作类功能（密码修改、Decky 安装、Steam 修复）的二次确认。
 * 半透明遮罩 + 居中弹窗，确认/取消两个按钮。
 */

import { CSSProperties, ReactNode } from 'react';

import { COLORS } from '../../utils/constants';

export interface ConfirmDialogProps {
  /** 是否显示对话框 */
  open: boolean;
  /** 对话框标题 */
  title: string;
  /** 提示信息 */
  message: ReactNode;
  /** 确认按钮文字 */
  confirmText?: string;
  /** 取消按钮文字 */
  cancelText?: string;
  /** 确认回调 */
  onConfirm: () => void;
  /** 取消回调 */
  onCancel: () => void;
}

/** 遮罩层样式 */
const overlayStyle: CSSProperties = {
  position: 'fixed',
  top: 0,
  left: 0,
  right: 0,
  bottom: 0,
  backgroundColor: 'rgba(0, 0, 0, 0.7)',
  display: 'flex',
  alignItems: 'center',
  justifyContent: 'center',
  zIndex: 1000,
};

/** 对话框容器样式 */
const dialogStyle: CSSProperties = {
  backgroundColor: COLORS.background,
  borderRadius: '12px',
  padding: '24px',
  maxWidth: '420px',
  width: '80%',
  border: `1px solid ${COLORS.border}`,
  boxShadow: '0 8px 32px rgba(0, 0, 0, 0.5)',
};

/** 标题样式 */
const titleStyle: CSSProperties = {
  fontSize: '18px',
  fontWeight: 700,
  color: COLORS.textPrimary,
  marginBottom: '12px',
};

/** 消息样式 */
const messageStyle: CSSProperties = {
  fontSize: '14px',
  color: COLORS.textSecondary,
  lineHeight: '1.6',
  marginBottom: '24px',
};

/** 按钮行样式 */
const buttonRowStyle: CSSProperties = {
  display: 'flex',
  gap: '12px',
  justifyContent: 'flex-end',
};

/** 按钮基础样式 */
const baseButtonStyle: CSSProperties = {
  padding: '8px 20px',
  borderRadius: '6px',
  fontSize: '14px',
  fontWeight: 600,
  cursor: 'pointer',
  border: 'none',
};

/** 确认按钮样式 */
const confirmButtonStyle: CSSProperties = {
  ...baseButtonStyle,
  backgroundColor: COLORS.success,
  color: '#ffffff',
};

/** 取消按钮样式 */
const cancelButtonStyle: CSSProperties = {
  ...baseButtonStyle,
  backgroundColor: COLORS.cardBackground,
  color: COLORS.textPrimary,
  border: `1px solid ${COLORS.border}`,
};

/**
 * 确认对话框组件。
 *
 * @example
 * <ConfirmDialog
 *   open={showConfirm}
 *   title="确认修改密码"
 *   message="确定要修改密码吗？"
 *   onConfirm={handleConfirm}
 *   onCancel={handleCancel}
 * />
 */
export function ConfirmDialog({
  open,
  title,
  message,
  confirmText = '确认',
  cancelText = '取消',
  onConfirm,
  onCancel,
}: ConfirmDialogProps) {
  if (!open) {
    return null;
  }

  return (
    <div style={overlayStyle} onClick={onCancel}>
      <div style={dialogStyle} onClick={(e) => e.stopPropagation()}>
        <div style={titleStyle}>{title}</div>
        <div style={messageStyle}>{message}</div>
        <div style={buttonRowStyle}>
          <button style={cancelButtonStyle} onClick={onCancel}>
            {cancelText}
          </button>
          <button style={confirmButtonStyle} onClick={onConfirm}>
            {confirmText}
          </button>
        </div>
      </div>
    </div>
  );
}
