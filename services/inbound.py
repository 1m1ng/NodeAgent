import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import grpc
from app.proxyman.command import command_pb2_grpc as proxyman_grpc
from app.proxyman.command import command_pb2 as proxyman_pb2

from utils import Config
import asyncio
import json
from utils.deserializer import recursive_deserializer
from google.protobuf.json_format import MessageToDict


async def get_inbounds():
    """获取Xray的入站连接信息，并完全反序列化所有嵌套的Proto"""
    async with grpc.aio.insecure_channel(f'{Config.GRPC_ADDRESS}') as channel:
        stub = proxyman_grpc.HandlerServiceStub(channel)
        request = proxyman_pb2.ListInboundsRequest() # type: ignore
        response = await stub.ListInbounds(request)
        inbounds = []
        for inbound in response.inbounds:
            # 反序列化每个入站的设置
            inbound = recursive_deserializer(MessageToDict(inbound, preserving_proto_field_name=False))
            inbounds.append(inbound)

        return inbounds




if __name__ == "__main__":    
    async def main():
        inbounds = await get_inbounds()
        print(json.dumps(inbounds, indent=2))

    asyncio.run(main())