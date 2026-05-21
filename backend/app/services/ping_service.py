"""
统一的延迟测试服务
"""
import subprocess
import platform
import time
import re
import socket
import shutil
from typing import Dict, Any


class PingService:
    """延迟测试服务"""
    
    @staticmethod
    def ping_server(ip: str, count: int = 4, timeout: int = 10) -> Dict[str, Any]:
        """
        测试服务器延迟

        Args:
            ip: 目标IP地址
            count: ping次数
            timeout: 超时时间（秒）

        Returns:
            Dict包含延迟测试结果
        """
        try:
            print(f"🔄 开始ping测试: {ip}")

            # 检查ping命令是否存在
            if not shutil.which("ping"):
                print(f"⚠️ ping命令不存在，使用TCP连接测试: {ip}")
                return PingService._tcp_ping(ip, timeout)

            # 根据操作系统选择ping命令
            if platform.system().lower() == "windows":
                cmd = ["ping", "-n", str(count), ip]
            else:
                cmd = ["ping", "-c", str(count), ip]

            start_time = time.time()

            # 执行ping命令
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=timeout
            )

            end_time = time.time()
            total_time = int((end_time - start_time) * 1000)

            if result.returncode == 0:
                # 解析ping结果
                ping_data = PingService._parse_ping_output(result.stdout, ip)
                print(f"✅ ping测试成功: {ip}, 平均延迟: {ping_data['avg']}ms")
                return ping_data
            else:
                # ping失败，尝试TCP连接测试
                print(f"❌ ping测试失败: {ip}，尝试TCP连接测试")
                return PingService._tcp_ping(ip, timeout)

        except subprocess.TimeoutExpired:
            print(f"⏰ ping测试超时: {ip}，尝试TCP连接测试")
            return PingService._tcp_ping(ip, timeout)
        except FileNotFoundError:
            print(f"⚠️ ping命令不存在，使用TCP连接测试: {ip}")
            return PingService._tcp_ping(ip, timeout)
        except Exception as e:
            print(f"💥 ping测试异常: {ip}, 错误: {e}，尝试TCP连接测试")
            return PingService._tcp_ping(ip, timeout)
    
    @staticmethod
    def _parse_ping_output(output: str, ip: str) -> Dict[str, Any]:
        """
        解析ping命令输出
        
        Args:
            output: ping命令输出
            ip: 目标IP
            
        Returns:
            解析后的ping数据
        """
        try:
            if platform.system().lower() == "windows":
                return PingService._parse_windows_ping(output)
            else:
                return PingService._parse_unix_ping(output)
        except Exception as e:
            print(f"解析ping输出失败: {e}")
            return {
                "avg": -1,
                "min": -1,
                "max": -1,
                "loss": 100,
                "status": "failed",
                "error": f"解析ping输出失败: {e}"
            }
    
    @staticmethod
    def _parse_windows_ping(output: str) -> Dict[str, Any]:
        """解析Windows ping输出"""
        times = []
        loss = 0
        
        # 提取延迟时间
        time_pattern = r'时间[<=](\d+)ms'
        matches = re.findall(time_pattern, output)
        
        if matches:
            times = [int(t) for t in matches]
        else:
            # 英文版Windows
            time_pattern = r'time[<=](\d+)ms'
            matches = re.findall(time_pattern, output)
            if matches:
                times = [int(t) for t in matches]
        
        # 提取丢包率
        loss_pattern = r'\((\d+)% 丢失\)|(\d+)% loss'
        loss_match = re.search(loss_pattern, output)
        if loss_match:
            loss = int(loss_match.group(1) or loss_match.group(2))
        
        if times:
            return {
                "avg": sum(times) // len(times),
                "min": min(times),
                "max": max(times),
                "loss": loss,
                "status": "success"
            }
        else:
            return {
                "avg": -1,
                "min": -1,
                "max": -1,
                "loss": 100,
                "status": "failed",
                "error": "无法从ping输出中提取延迟数据"
            }
    
    @staticmethod
    def _parse_unix_ping(output: str) -> Dict[str, Any]:
        """解析Unix/Linux ping输出（兼容 busybox、iputils、多语言与汇总行）"""
        times = []
        loss = 0

        # 1) 提取每次应答的 time 值（兼容 "time=12.3 ms" 或 "time=12.3ms" 或 "time<1 ms"）
        time_pattern = r'time[=<]\s*(\d+(?:\.\d+)?)\s*ms'
        matches = re.findall(time_pattern, output)
        if matches:
            try:
                times = [float(t) for t in matches]
            except Exception:
                times = []

        # 2) 提取丢包率（兼容小数）
        loss_pattern = r'(\d+(?:\.\d+)?)%\s*packet loss'
        loss_match = re.search(loss_pattern, output)
        if loss_match:
            try:
                loss = int(round(float(loss_match.group(1))))
            except Exception:
                loss = 0

        # 3) 如果没有逐次 time 值，尝试解析汇总行（rtt/round-trip min/avg/max/... = a/b/c/d ms）
        if not times:
            summary_pattern = r'(?:rtt|round-trip).*?=\s*([\d\.]+)/([\d\.]+)/([\d\.]+)/([\d\.]+)\s*ms'
            m = re.search(summary_pattern, output, re.IGNORECASE)
            if m:
                try:
                    min_v = float(m.group(1))
                    avg_v = float(m.group(2))
                    max_v = float(m.group(3))
                    return {
                        "avg": int(round(avg_v)),
                        "min": int(round(min_v)),
                        "max": int(round(max_v)),
                        "loss": loss,
                        "status": "success"
                    }
                except Exception:
                    pass

        # 4) 正常路径：有逐次 time 值
        if times:
            return {
                "avg": int(round(sum(times) / len(times))),
                "min": int(round(min(times))),
                "max": int(round(max(times))),
                "loss": loss,
                "status": "success"
            }

        # 5) 全部解析失败
        return {
            "avg": -1,
            "min": -1,
            "max": -1,
            "loss": 100 if loss == 0 else loss,
            "status": "failed",
            "error": "无法从ping输出中提取延迟数据"
        }

    @staticmethod
    def _tcp_ping(ip: str, timeout: int = 10, count: int = 4) -> Dict[str, Any]:
        """
        使用TCP连接测试延迟（ping命令不可用时的备用方案）

        Args:
            ip: 目标IP地址
            timeout: 超时时间（秒）
            count: 测试次数

        Returns:
            Dict包含延迟测试结果
        """
        try:
            print(f"🔌 开始TCP连接测试: {ip}")

            # 常用端口列表，优先测试HTTP和HTTPS
            test_ports = [80, 443, 22, 21, 25, 53, 110, 143, 993, 995]

            times = []
            successful_tests = 0

            for i in range(count):
                best_time = None

                # 尝试多个端口，取最快的响应时间
                for port in test_ports:
                    try:
                        start_time = time.time()
                        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                        sock.settimeout(timeout / len(test_ports))  # 分配时间给每个端口

                        result = sock.connect_ex((ip, port))
                        end_time = time.time()

                        sock.close()

                        if result == 0:  # 连接成功
                            response_time = int((end_time - start_time) * 1000)
                            if best_time is None or response_time < best_time:
                                best_time = response_time
                            break  # 找到可连接的端口就停止

                    except Exception:
                        continue

                if best_time is not None:
                    times.append(best_time)
                    successful_tests += 1
                    print(f"  第{i+1}次测试: {best_time}ms")
                else:
                    print(f"  第{i+1}次测试: 超时")

                # 测试间隔
                if i < count - 1:
                    time.sleep(0.5)

            if times:
                avg_time = sum(times) // len(times)
                min_time = min(times)
                max_time = max(times)
                loss_rate = int((count - successful_tests) / count * 100)

                print(f"✅ TCP连接测试完成: {ip}, 平均延迟: {avg_time}ms, 丢包率: {loss_rate}%")

                return {
                    "avg": avg_time,
                    "min": min_time,
                    "max": max_time,
                    "loss": loss_rate,
                    "status": "success",
                    "method": "tcp_connect",
                    "note": "使用TCP连接测试（ping不可用）"
                }
            else:
                print(f"❌ TCP连接测试失败: {ip}, 所有端口均无法连接")
                return {
                    "avg": -1,
                    "min": -1,
                    "max": -1,
                    "loss": 100,
                    "status": "failed",
                    "method": "tcp_connect",
                    "error": "所有测试端口均无法连接"
                }

        except Exception as e:
            print(f"💥 TCP连接测试异常: {ip}, 错误: {e}")
            return {
                "avg": -1,
                "min": -1,
                "max": -1,
                "loss": 100,
                "status": "error",
                "method": "tcp_connect",
                "error": str(e)
            }


# 全局实例
ping_service = PingService()
