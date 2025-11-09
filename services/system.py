import psutil
import requests
import socketio
import asyncio


async def get_system_info():
    """获取系统信息，包括CPU使用率、内存使用情况、硬盘使用情况和IP地址"""
    cpu_usage = psutil.cpu_percent(interval=1)
    memory = psutil.virtual_memory()
    memory_used = memory.used
    memory_total = memory.total
    disk = psutil.disk_usage('/')
    disk_used = disk.used
    disk_total = disk.total
    ip_address = requests.get('https://api.ipify.org').text

    return {
        'cpu_usage': cpu_usage,
        'memory_used': memory_used,
        'memory_total': memory_total,
        'disk_used': disk_used,
        'disk_total': disk_total,
        'ip_address': ip_address
    }

async def system_monitor(sio: socketio.AsyncClient):
    while True:
        system_info = await get_system_info()
        await sio.emit('system_info', system_info, namespace='/server')
        await asyncio.sleep(10)