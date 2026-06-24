"""系统信息采集模块 — P0-3。

并行采集 CPU、内存、存储、电池、系统版本信息，
组装为 SystemInfo dict 返回前端。

采集方式:
    - CPU: lscpu + /sys/class/hwmon 读取温度 + /proc/stat 计算使用率
    - 内存: free -m
    - 存储: df -h /
    - 电池: /sys/class/power_supply/BAT*
    - 系统: /etc/os-release + uname
"""

import asyncio
import os
import re
from typing import Dict

from backend.core.command_executor import CommandExecutor
from backend.core.logger import PluginLogger


class SystemInfoCollector:
    """系统信息采集器。

    通过 CommandExecutor 执行系统命令，并行采集各项系统信息。
    某项采集失败时返回默认值，不影响其他项。
    """

    def __init__(self, executor: CommandExecutor, logger: PluginLogger):
        """初始化系统信息采集器。

        Args:
            executor: 命令执行引擎
            logger: 日志记录器
        """
        self._executor = executor
        self._logger = logger

    async def collect(self) -> dict:
        """并行采集全部系统信息。

        Returns:
            SystemInfo 字典，包含 cpu/memory/storage/battery/os 五个子项
        """
        self._logger.info('采集系统信息 → 开始')

        # 并行采集各项信息，单项失败不影响其他项
        cpu_task = self._safe_collect(self._get_cpu_info, 'CPU')
        mem_task = self._safe_collect(self._get_memory_info, '内存')
        storage_task = self._safe_collect(self._get_storage_info, '存储')
        battery_task = self._safe_collect(self._get_battery_info, '电池')
        os_task = self._safe_collect(self._get_os_info, '系统版本')

        cpu_info, mem_info, storage_info, battery_info, os_info = (
            await asyncio.gather(
                cpu_task, mem_task, storage_task, battery_task, os_task
            )
        )

        result = {
            'cpu': cpu_info,
            'memory': mem_info,
            'storage': storage_info,
            'battery': battery_info,
            'os': os_info,
        }

        self._logger.info('采集系统信息 → 成功')
        return result

    async def _safe_collect(self, collector, item_name: str) -> dict:
        """安全采集单项信息，失败时返回默认值。

        Args:
            collector: 采集方法
            item_name: 信息项名称（用于日志）

        Returns:
            采集结果字典，失败时返回包含错误标记的默认字典
        """
        try:
            return await collector()
        except Exception as e:
            self._logger.warning(f'采集{item_name}信息失败: {e}')
            return {'error': '暂不可用'}

    async def _get_cpu_info(self) -> dict:
        """采集 CPU 信息：型号、核心数、使用率、温度。

        Returns:
            CPU 信息字典
        """
        # 获取 CPU 型号和核心数
        result = await self._executor.execute('lscpu')
        cpu_model = '未知'
        core_count = 0

        if result.success:
            # 匹配型号名称
            model_match = re.search(
                r'Model name:\s*(.+)', result.stdout
            )
            if model_match:
                cpu_model = model_match.group(1).strip()

            # 匹配核心数
            core_match = re.search(
                r'CPU\(s\):\s*(\d+)', result.stdout
            )
            if core_match:
                core_count = int(core_match.group(1))

        # 计算 CPU 使用率（通过 /proc/stat 两次采样）
        usage = await self._calculate_cpu_usage()

        # 读取 CPU 温度
        temperature = await self._read_cpu_temperature()

        return {
            'model': cpu_model,
            'core_count': core_count,
            'usage': usage,
            'temperature': temperature,
        }

    async def _calculate_cpu_usage(self) -> int:
        """通过 /proc/stat 两次采样计算 CPU 使用率。

        Returns:
            CPU 使用率百分比（0-100 整数）
        """
        try:
            # 第一次采样
            result1 = await self._executor.execute('cat /proc/stat')
            if not result1.success:
                return 0
            line1 = result1.stdout.split('\n')[0]
            fields1 = line1.split()[1:]
            total1 = sum(int(f) for f in fields1)
            idle1 = int(fields1[3])

            # 等待 100ms
            await asyncio.sleep(0.1)

            # 第二次采样
            result2 = await self._executor.execute('cat /proc/stat')
            if not result2.success:
                return 0
            line2 = result2.stdout.split('\n')[0]
            fields2 = line2.split()[1:]
            total2 = sum(int(f) for f in fields2)
            idle2 = int(fields2[3])

            # 计算使用率
            total_diff = total2 - total1
            idle_diff = idle2 - idle1
            if total_diff == 0:
                return 0
            usage = int(((total_diff - idle_diff) / total_diff) * 100)
            return max(0, min(100, usage))
        except Exception:
            return 0

    async def _read_cpu_temperature(self) -> int:
        """读取 CPU 温度。

        尝试从 /sys/class/hwmon 读取温度传感器数据。

        Returns:
            CPU 温度（°C 整数），读取失败返回 0
        """
        try:
            # 尝试常见温度传感器路径
            temp_paths = [
                '/sys/class/hwmon/hwmon0/temp1_input',
                '/sys/class/hwmon/hwmon1/temp1_input',
                '/sys/class/hwmon/hwmon2/temp1_input',
                '/sys/class/thermal/thermal_zone0/temp',
            ]

            for path in temp_paths:
                if os.path.exists(path):
                    with open(path, 'r') as f:
                        raw = f.read().strip()
                        # 温度值通常以毫摄氏度为单位
                        temp = int(raw) // 1000
                        if 0 < temp < 150:
                            return temp

            return 0
        except Exception:
            return 0

    async def _get_memory_info(self) -> dict:
        """采集内存信息：总量、已用、使用率。

        通过 free -m 获取内存数据，单位转换为 GB。

        Returns:
            内存信息字典
        """
        result = await self._executor.execute('free -m')
        total = 0.0
        used = 0.0
        percentage = 0

        if result.success:
            lines = result.stdout.split('\n')
            # 查找 Mem: 行
            for line in lines:
                if line.startswith('Mem:'):
                    fields = line.split()
                    if len(fields) >= 3:
                        total_mb = int(fields[1])
                        used_mb = int(fields[2])
                        total = round(total_mb / 1024, 1)
                        used = round(used_mb / 1024, 1)
                        if total > 0:
                            percentage = int((used_mb / total_mb) * 100)
                    break

        return {
            'total': total,
            'used': used,
            'percentage': percentage,
        }

    async def _get_storage_info(self) -> dict:
        """采集根分区存储信息：总量、已用、使用率、设备路径。

        通过 df -h / 获取存储数据。

        Returns:
            存储信息字典
        """
        result = await self._executor.execute('df -h /')
        total = 0.0
        used = 0.0
        percentage = 0
        device = '未知'

        if result.success:
            lines = result.stdout.strip().split('\n')
            if len(lines) >= 2:
                # 第二行是根分区数据
                fields = lines[1].split()
                if len(fields) >= 6:
                    device = fields[0]
                    # 解析总量和已用（如 "468G" → 468.0）
                    total = self._parse_size(fields[1])
                    used = self._parse_size(fields[2])
                    # 使用率（如 "52%" → 52）
                    pct_str = fields[4].replace('%', '')
                    percentage = int(pct_str) if pct_str.isdigit() else 0

        return {
            'total': total,
            'used': used,
            'percentage': percentage,
            'device': device,
        }

    def _parse_size(self, size_str: str) -> float:
        """解析 df -h 输出的大小字符串为 GB 浮点数。

        Args:
            size_str: 大小字符串，如 "468G"、"1.5T"、"512M"

        Returns:
            以 GB 为单位的浮点数
        """
        try:
            size_str = size_str.strip()
            if size_str.endswith('T'):
                return round(float(size_str[:-1]) * 1024, 1)
            elif size_str.endswith('G'):
                return round(float(size_str[:-1]), 1)
            elif size_str.endswith('M'):
                return round(float(size_str[:-1]) / 1024, 1)
            elif size_str.endswith('K'):
                return round(float(size_str[:-1]) / (1024 * 1024), 1)
            else:
                return round(float(size_str) / (1024 * 1024 * 1024), 1)
        except (ValueError, IndexError):
            return 0.0

    async def _get_battery_info(self) -> dict:
        """采集电池信息：电量、状态、健康状态。

        从 /sys/class/power_supply/BAT* 读取电池数据。

        Returns:
            电池信息字典
        """
        percentage = 0
        status = '未知'
        health = '未知'

        try:
            # 查找电池设备
            power_supply_dir = '/sys/class/power_supply'
            if os.path.exists(power_supply_dir):
                for name in os.listdir(power_supply_dir):
                    if name.startswith('BAT'):
                        bat_dir = os.path.join(power_supply_dir, name)
                        # 读取电量百分比
                        capacity_path = os.path.join(bat_dir, 'capacity')
                        if os.path.exists(capacity_path):
                            with open(capacity_path, 'r') as f:
                                raw = f.read().strip()
                                if raw.isdigit():
                                    percentage = int(raw)

                        # 读取充电状态
                        status_path = os.path.join(bat_dir, 'status')
                        if os.path.exists(status_path):
                            with open(status_path, 'r') as f:
                                raw_status = f.read().strip()
                                status = self._map_battery_status(raw_status)

                        # 读取健康状态
                        health_path = os.path.join(bat_dir, 'health')
                        if os.path.exists(health_path):
                            with open(health_path, 'r') as f:
                                health = f.read().strip()
                        else:
                            # 无健康信息时根据电量估算
                            health = '正常' if percentage > 20 else '电量低'

                        break
        except Exception:
            pass

        return {
            'percentage': percentage,
            'status': status,
            'health': health,
        }

    def _map_battery_status(self, raw_status: str) -> str:
        """将内核电池状态映射为用户友好文案。

        Args:
            raw_status: 内核原始状态字符串

        Returns:
            友好的状态文案
        """
        status_map = {
            'Charging': '充电中',
            'Discharging': '放电中',
            'Full': '已充满',
            'Not charging': '未充电',
            'Unknown': '未知',
        }
        return status_map.get(raw_status, raw_status)

    async def _get_os_info(self) -> dict:
        """采集操作系统信息：SteamOS 版本、内核版本、主机名。

        通过 /etc/os-release 和 uname 获取系统信息。

        Returns:
            操作系统信息字典
        """
        steamos_version = '未知'
        kernel_version = '未知'
        hostname = '未知'

        # 读取 /etc/os-release
        result = await self._executor.execute('cat /etc/os-release')
        if result.success:
            # 匹配 VERSION_ID
            version_match = re.search(
                r'VERSION_ID="?([^"\n]+)"?', result.stdout
            )
            if version_match:
                steamos_version = version_match.group(1).strip()

        # 读取内核版本
        result = await self._executor.execute('uname -r')
        if result.success:
            kernel_version = result.stdout.strip()

        # 读取主机名
        result = await self._executor.execute('hostname')
        if result.success:
            hostname = result.stdout.strip()

        return {
            'steamos_version': steamos_version,
            'kernel_version': kernel_version,
            'hostname': hostname,
        }
