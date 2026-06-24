/**
 * PasswordPage — 密码修改页面
 *
 * 输入新密码 + 确认密码 → 前端校验 → 二次确认弹窗 → 调用后端修改密码。
 * 密码不写入日志，操作需二次确认。
 */

import { ChangeEvent, CSSProperties, useState } from 'react';

import { useAsyncAction } from '../../hooks/useAsyncAction';
import { COLORS, MIN_PASSWORD_LENGTH } from '../../utils/constants';
import { changePassword } from '../../utils/api';
import { PageContainer } from '../layout/PageContainer';
import { ConfirmDialog } from '../shared/ConfirmDialog';
import { StatusBadge } from '../shared/StatusBadge';

/** 输入框容器样式 */
const inputContainerStyle: CSSProperties = {
  marginBottom: '16px',
};

/** 标签样式 */
const labelStyle: CSSProperties = {
  display: 'block',
  fontSize: '14px',
  color: COLORS.textSecondary,
  marginBottom: '6px',
};

/** 输入框样式 */
const inputStyle: CSSProperties = {
  width: '100%',
  padding: '10px 12px',
  borderRadius: '8px',
  backgroundColor: COLORS.background,
  border: `1px solid ${COLORS.border}`,
  color: COLORS.textPrimary,
  fontSize: '16px',
  outline: 'none',
  boxSizing: 'border-box',
};

/** 按钮样式 */
const buttonStyle: CSSProperties = {
  padding: '12px 32px',
  borderRadius: '8px',
  backgroundColor: COLORS.success,
  color: '#ffffff',
  fontSize: '16px',
  fontWeight: 600,
  border: 'none',
  cursor: 'pointer',
  marginTop: '8px',
};

/** 禁用按钮样式 */
const disabledButtonStyle: CSSProperties = {
  ...buttonStyle,
  backgroundColor: COLORS.cardBackground,
  color: COLORS.textSecondary,
  cursor: 'not-allowed',
  opacity: 0.6,
};

/** 提示文字样式 */
const hintStyle: CSSProperties = {
  fontSize: '13px',
  color: COLORS.textSecondary,
  marginTop: '4px',
  lineHeight: '1.5',
};

/**
 * 密码修改页面组件。
 */
export function PasswordPage() {
  const [newPassword, setNewPassword] = useState('');
  const [confirmPassword, setConfirmPassword] = useState('');
  const [validationError, setValidationError] = useState('');
  const [showConfirm, setShowConfirm] = useState(false);

  // 使用 useAsyncAction 管理修改密码的异步操作
  const { status, error, execute } = useAsyncAction(() =>
    changePassword(newPassword)
  );

  const isLoading = status === 'loading';
  const isSuccess = status === 'success';
  const isError = status === 'error';

  /** 密码输入变化处理 */
  const handleNewPasswordChange = (e: ChangeEvent<HTMLInputElement>) => {
    setNewPassword(e.target.value);
    setValidationError('');
  };

  /** 确认密码输入变化处理 */
  const handleConfirmPasswordChange = (e: ChangeEvent<HTMLInputElement>) => {
    setConfirmPassword(e.target.value);
    setValidationError('');
  };

  /** 前端校验 */
  const validate = (): boolean => {
    if (!newPassword) {
      setValidationError('请输入新密码');
      return false;
    }
    if (newPassword.length < MIN_PASSWORD_LENGTH) {
      setValidationError(`密码长度至少需要 ${MIN_PASSWORD_LENGTH} 个字符`);
      return false;
    }
    if (newPassword !== confirmPassword) {
      setValidationError('两次输入的密码不一致');
      return false;
    }
    return true;
  };

  /** 点击修改密码按钮 */
  const handleModifyClick = () => {
    if (!validate()) {
      return;
    }
    // 弹出二次确认对话框
    setShowConfirm(true);
  };

  /** 确认修改 */
  const handleConfirm = async () => {
    setShowConfirm(false);
    await execute();
  };

  /** 取消修改 */
  const handleCancel = () => {
    setShowConfirm(false);
  };

  return (
    <PageContainer
      title="修改默认密码"
      subtitle="Steam Deck 默认密码为 deck，建议修改为自定义密码以保护安全"
    >
      {/* 密码输入区 */}
      <div style={inputContainerStyle}>
        <label style={labelStyle}>新密码</label>
        <input
          type="password"
          value={newPassword}
          onChange={handleNewPasswordChange}
          placeholder="请输入新密码"
          style={inputStyle}
          disabled={isLoading}
        />
      </div>

      <div style={inputContainerStyle}>
        <label style={labelStyle}>确认新密码</label>
        <input
          type="password"
          value={confirmPassword}
          onChange={handleConfirmPasswordChange}
          placeholder="请再次输入新密码"
          style={inputStyle}
          disabled={isLoading}
        />
      </div>

      {/* 校验错误提示 */}
      {validationError && (
        <StatusBadge status="warning" text={validationError} />
      )}

      {/* 操作结果状态 */}
      {isSuccess && (
        <StatusBadge status="success" text="密码修改成功" />
      )}
      {isError && (
        <StatusBadge status="error" text={error || '密码修改失败'} />
      )}

      <div style={hintStyle}>
        ⚠️ 密码至少 {MIN_PASSWORD_LENGTH} 个字符，修改后请牢记新密码
      </div>

      {/* 修改按钮 */}
      <button
        style={isLoading ? disabledButtonStyle : buttonStyle}
        onClick={handleModifyClick}
        disabled={isLoading}
      >
        {isLoading ? '正在修改...' : '修改密码'}
      </button>

      {/* 二次确认对话框 */}
      <ConfirmDialog
        open={showConfirm}
        title="确认修改密码"
        message="确定要修改 deck 用户密码吗？修改后请使用新密码登录。"
        confirmText="确认修改"
        cancelText="取消"
        onConfirm={handleConfirm}
        onCancel={handleCancel}
      />
    </PageContainer>
  );
}
