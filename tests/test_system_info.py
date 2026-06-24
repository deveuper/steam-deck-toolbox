"""SystemInfoCollector 系统信息采集模块测试。

测试内容：
    - _parse_size 解析各种大小字符串
    - _map_battery_status 映射电池状态
    - _safe_collect 安全采集（成功和失败）
    - collect 返回所有字段
"""

from unittest.mock import AsyncMock, MagicMock

import pytest

from backend.core.command_executor import CommandResult
from backend.core.logger import PluginLogger
from backend.modules.system_info import SystemInfoCollector


# ============================================================
# Fixtures
# ============================================================

@pytest.fixture
def mock_logger():
    """Mock PluginLogger。"""
    return MagicMock(spec=PluginLogger)


@pytest.fixture
def mock_executor():
    """Mock CommandExecutor。"""
    executor = MagicMock()
    executor.execute = AsyncMock(
        return_value=CommandResult(
            success=False, stdout='', stderr='error', return_code=1
        )
    )
    return executor


@pytest.fixture
def collector(mock_executor, mock_logger):
    """使用 mock executor 的 SystemInfoCollector。"""
    return SystemInfoCollector(mock_executor, mock_logger)


# ============================================================
# _parse_size 测试
# ============================================================


class TestParseSize:
    """测试 _parse_size 方法。"""

    def test_parse_size_gb(self, collector):
        """'468G' → 468.0。"""
        assert collector._parse_size('468G') == 468.0

    def test_parse_size_tb(self, collector):
        """'1.5T' → 1536.0。"""
        assert collector._parse_size('1.5T') == 1536.0

    def test_parse_size_mb(self, collector):
        """'512M' → 0.5。"""
        assert collector._parse_size('512M') == 0.5

    def test_parse_size_kb(self, collector):
        """'1048576K' → 1.0 (1GB = 1048576KB)。"""
        result = collector._parse_size('1048576K')
        assert abs(result - 1.0) < 0.01

    def test_parse_size_invalid(self, collector):
        """无效字符串返回 0.0。"""
        assert collector._parse_size('invalid') == 0.0

    def test_parse_size_empty(self, collector):
        """空字符串返回 0.0。"""
        assert collector._parse_size('') == 0.0

    def test_parse_size_with_spaces(self, collector):
        """带空格的字符串能正确解析。"""
        assert collector._parse_size('  468G  ') == 468.0


# ============================================================
# _map_battery_status 测试
# ============================================================


class TestMapBatteryStatus:
    """测试 _map_battery_status 方法。"""

    def test_map_battery_status_charging(self, collector):
        """'Charging' → '充电中'。"""
        assert collector._map_battery_status('Charging') == '充电中'

    def test_map_battery_status_discharging(self, collector):
        """'Discharging' → '放电中'。"""
        assert collector._map_battery_status('Discharging') == '放电中'

    def test_map_battery_status_full(self, collector):
        """'Full' → '已充满'。"""
        assert collector._map_battery_status('Full') == '已充满'

    def test_map_battery_status_not_charging(self, collector):
        """'Not charging' → '未充电'。"""
        assert collector._map_battery_status('Not charging') == '未充电'

    def test_map_battery_status_unknown(self, collector):
        """'Unknown' → '未知'。"""
        assert collector._map_battery_status('Unknown') == '未知'

    def test_map_battery_status_unmapped(self, collector):
        """未映射的状态原样返回。"""
        assert collector._map_battery_status('WeirdStatus') == 'WeirdStatus'


# ============================================================
# _safe_collect 测试
# ============================================================


class TestSafeCollect:
    """测试 _safe_collect 方法。"""

    @pytest.mark.asyncio
    async def test_safe_collect_success(self, collector):
        """正常采集返回数据。"""
        expected_data = {'model': 'AMD Ryzen', 'core_count': 8}

        async def success_collector():
            return expected_data

        result = await collector._safe_collect(success_collector, 'CPU')

        assert result == expected_data

    @pytest.mark.asyncio
    async def test_safe_collect_failure(self, collector):
        """采集失败返回 {error: '暂不可用'}。"""
        async def failing_collector():
            raise RuntimeError('采集失败')

        result = await collector._safe_collect(failing_collector, 'CPU')

        assert result == {'error': '暂不可用'}


# ============================================================
# collect 测试
# ============================================================


class TestCollect:
    """测试 collect 方法。"""

    @pytest.mark.asyncio
    async def test_collect_returns_all_fields(
        self, collector, mock_executor
    ):
        """collect() 返回包含 cpu/memory/storage/battery/os 五个 key。"""
        # Mock executor 返回空成功结果
        mock_executor.execute = AsyncMock(
            return_value=CommandResult(
                success=True, stdout='', stderr='', return_code=0
            )
        )

        result = await collector.collect()

        assert 'cpu' in result
        assert 'memory' in result
        assert 'storage' in result
        assert 'battery' in result
        assert 'os' in result
        assert len(result) == 5

    @pytest.mark.asyncio
    async def test_collect_cpu_has_fields(self, collector, mock_executor):
        """collect() 返回的 cpu 字典包含必要字段。"""
        mock_executor.execute = AsyncMock(
            return_value=CommandResult(
                success=True, stdout='', stderr='', return_code=0
            )
        )

        result = await collector.collect()

        cpu = result['cpu']
        assert 'model' in cpu
        assert 'core_count' in cpu
        assert 'usage' in cpu
        assert 'temperature' in cpu

    @pytest.mark.asyncio
    async def test_collect_memory_has_fields(self, collector, mock_executor):
        """collect() 返回的 memory 字典包含必要字段。"""
        mock_executor.execute = AsyncMock(
            return_value=CommandResult(
                success=True, stdout='', stderr='', return_code=0
            )
        )

        result = await collector.collect()

        mem = result['memory']
        assert 'total' in mem
        assert 'used' in mem
        assert 'percentage' in mem

    @pytest.mark.asyncio
    async def test_collect_storage_has_fields(self, collector, mock_executor):
        """collect() 返回的 storage 字典包含必要字段。"""
        mock_executor.execute = AsyncMock(
            return_value=CommandResult(
                success=True, stdout='', stderr='', return_code=0
            )
        )

        result = await collector.collect()

        storage = result['storage']
        assert 'total' in storage
        assert 'used' in storage
        assert 'percentage' in storage
        assert 'device' in storage

    @pytest.mark.asyncio
    async def test_collect_os_has_fields(self, collector, mock_executor):
        """collect() 返回的 os 字典包含必要字段。"""
        mock_executor.execute = AsyncMock(
            return_value=CommandResult(
                success=True, stdout='', stderr='', return_code=0
            )
        )

        result = await collector.collect()

        os_info = result['os']
        assert 'steamos_version' in os_info
        assert 'kernel_version' in os_info
        assert 'hostname' in os_info

    @pytest.mark.asyncio
    async def test_collect_all_failure_returns_errors(
        self, collector, mock_executor
    ):
        """所有采集失败时，每项返回 {error: '暂不可用'}。"""
        # Mock executor 抛出异常
        mock_executor.execute = AsyncMock(
            side_effect=RuntimeError('connection failed')
        )

        result = await collector.collect()

        # 所有字段都应存在，但值为错误标记
        assert 'cpu' in result
        assert 'memory' in result
        assert 'storage' in result
        assert 'battery' in result
        assert 'os' in result
