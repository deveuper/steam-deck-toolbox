/**
 * SystemInfoPage — 系统信息 Dashboard 页面
 *
 * 实时展示 CPU/内存/存储/电池/系统版本信息。
 * 每 5 秒自动刷新，通过 useSystemInfo Hook 管理定时器。
 */

import { CSSProperties } from 'react';

import { useSystemInfo } from '../../hooks/useSystemInfo';
import { COLORS } from '../../utils/constants';
import { PageContainer } from '../layout/PageContainer';
import { InfoCard } from '../shared/InfoCard';
import { StatusBadge } from '../shared/StatusBadge';

/** 卡片网格容器样式 */
const gridStyle: CSSProperties = {
  display: 'flex',
  flexWrap: 'wrap',
  gap: '4px',
};

/** 数值大字样式 */
const bigNumberStyle: CSSProperties = {
  fontSize: '28px',
  fontWeight: 700,
  color: COLORS.accent,
  marginBottom: '4px',
};

/** 详情行样式 */
const detailRowStyle: CSSProperties = {
  fontSize: '14px',
  color: COLORS.textSecondary,
  lineHeight: '1.8',
};

/** 系统版本卡片样式 */
const versionCardStyle: CSSProperties = {
  backgroundColor: COLORS.cardBackground,
  borderRadius: '12px',
  padding: '16px',
  margin: '6px',
  border: `1px solid ${COLORS.border}`,
};

/** 加载提示样式 */
const loadingStyle: CSSProperties = {
  textAlign: 'center',
  padding: '40px',
  color: COLORS.textSecondary,
  fontSize: '16px',
};

/**
 * 系统信息页面组件。
 *
 * 使用 useSystemInfo Hook 自动轮询采集系统信息，
 * 以卡片形式展示各项数据。
 */
export function SystemInfoPage() {
  const { data, loading, error, refresh } = useSystemInfo();

  // 加载中且无数据
  if (loading && !data) {
    return (
      <PageContainer title="系统信息" subtitle="实时展示设备运行状态">
        <div style={loadingStyle}>正在采集系统信息...</div>
      </PageContainer>
    );
  }

  // 出错且无数据
  if (error && !data) {
    return (
      <PageContainer title="系统信息" subtitle="实时展示设备运行状态">
        <StatusBadge status="error" text={`采集失败: ${error}`} />
        <button
          onClick={refresh}
          style={{
            padding: '8px 20px',
            borderRadius: '6px',
            backgroundColor: COLORS.cardBackground,
            color: COLORS.textPrimary,
            border: `1px solid ${COLORS.border}`,
            cursor: 'pointer',
          }}
        >
          重新采集
        </button>
      </PageContainer>
    );
  }

  // 数据不存在（防御性检查）
  if (!data) {
    return (
      <PageContainer title="系统信息" subtitle="实时展示设备运行状态">
        <div style={loadingStyle}>暂无数据</div>
      </PageContainer>
    );
  }

  return (
    <PageContainer
      title="系统信息"
      subtitle="每 5 秒自动刷新 · 点击右上角手动刷新"
    >
      <div style={{ display: 'flex', justifyContent: 'flex-end', marginBottom: '8px' }}>
        <button
          onClick={refresh}
          style={{
            padding: '6px 16px',
            borderRadius: '6px',
            backgroundColor: COLORS.cardBackground,
            color: COLORS.accent,
            border: `1px solid ${COLORS.border}`,
            cursor: 'pointer',
            fontSize: '13px',
          }}
        >
          🔄 刷新
        </button>
      </div>

      <div style={gridStyle}>
        {/* CPU 信息卡片 */}
        <InfoCard title="CPU" icon="🔲">
          <div style={bigNumberStyle}>{data.cpu.usage}%</div>
          <div style={detailRowStyle}>
            <div>温度: {data.cpu.temperature}°C</div>
            <div>核心: {data.cpu.core_count} 核</div>
            <div style={{ fontSize: '12px', marginTop: '4px', color: COLORS.textSecondary }}>
              {data.cpu.model}
            </div>
          </div>
        </InfoCard>

        {/* 内存信息卡片 */}
        <InfoCard title="内存" icon="💾">
          <div style={bigNumberStyle}>{data.memory.percentage}%</div>
          <div style={detailRowStyle}>
            <div>
              已用: {data.memory.used} GB / {data.memory.total} GB
            </div>
          </div>
        </InfoCard>

        {/* 存储信息卡片 */}
        <InfoCard title="存储" icon="💿">
          <div style={bigNumberStyle}>{data.storage.percentage}%</div>
          <div style={detailRowStyle}>
            <div>
              已用: {data.storage.used} GB / {data.storage.total} GB
            </div>
            <div style={{ fontSize: '12px', marginTop: '4px' }}>
              {data.storage.device}
            </div>
          </div>
        </InfoCard>

        {/* 电池信息卡片 */}
        <InfoCard title="电池" icon="🔋">
          <div style={bigNumberStyle}>{data.battery.percentage}%</div>
          <div style={detailRowStyle}>
            <div>状态: {data.battery.status}</div>
            <div>健康: {data.battery.health}</div>
          </div>
        </InfoCard>
      </div>

      {/* 系统版本信息 */}
      <div style={versionCardStyle}>
        <div
          style={{
            fontSize: '14px',
            color: COLORS.textSecondary,
            marginBottom: '8px',
            fontWeight: 600,
          }}
        >
          🖥️ 系统版本
        </div>
        <div style={detailRowStyle}>
          <div>SteamOS: {data.os.steamos_version}</div>
          <div>内核: {data.os.kernel_version}</div>
          <div>主机名: {data.os.hostname}</div>
        </div>
      </div>
    </PageContainer>
  );
}
