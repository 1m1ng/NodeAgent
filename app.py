import socketio
import asyncio
from utils import Config
from services import system_monitor, inbound

# 创建一个异步Socket.IO客户端实例
sio: socketio.AsyncClient = socketio.AsyncClient()


# 连接到服务器
@sio.event
async def connect():
    print("Successfully connected to the server.")

@sio.event
async def disconnect():
    print("Disconnected from the server.")

@sio.event
async def get_inbounds():
    inbounds = await inbound.get_inbounds()
    await sio.emit('xray_inbounds', inbounds, namespace='/server')

async def main():
    try:
        await sio.connect(Config.URL, namespaces='/server', auth={'uuid': Config.UUID})
        
        await asyncio.gather(
            system_monitor(sio)
        )
    except Exception as e:
        print(f"SocketIO error: {e}")
    finally:
        await sio.disconnect()


if __name__ == "__main__":
    asyncio.run(main())