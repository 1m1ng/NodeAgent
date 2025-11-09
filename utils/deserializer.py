from google.protobuf.json_format import MessageToDict
import base64
import sys

from app.proxyman import config_pb2 as proxyman_config_pb2
from transport.internet.reality import config_pb2 as reality_config_pb2
from proxy.vless.inbound import config_pb2 as vless_inbound_pb2
from proxy.vless import account_pb2 as vless_account_pb2
from proxy.shadowsocks import config_pb2 as shadowsocks_config_pb2

PB_TYPE_MAP = {
    "xray.app.proxyman.ReceiverConfig": [proxyman_config_pb2, 'ReceiverConfig'],
    "xray.proxy.vless.inbound.Config": [vless_inbound_pb2, 'Config'],
    "xray.transport.internet.reality.Config": [reality_config_pb2, 'Config'],
    "xray.proxy.vless.Account": [vless_account_pb2, 'Account'],
    "xray.proxy.shadowsocks.ServerConfig": [shadowsocks_config_pb2, 'ServerConfig'],
    "xray.proxy.shadowsocks.Account": [shadowsocks_config_pb2, 'Account'],
}

def deserialize_typed_message(type: str, value: bytes) -> object:
    """
    辅助函数：根据类型名称反序列化 Base64 编码的 value。
    """
    pb_class = PB_TYPE_MAP.get(type)
    
    if pb_class:
        try:
            proto_instance = getattr(pb_class[0], pb_class[1])()
            proto_instance.ParseFromString(value)

            # 将 Proto 消息转换API为字典
            new_dict = MessageToDict(proto_instance, preserving_proto_field_name=False)

            # **关键的递归调用**：
            # 新生成的字典本身可能包含 {type, value}，
            # 所以我们必须对它再次调用 recursive_deserializer。
            return recursive_deserializer(new_dict)
        except Exception as e:
            print(f"Error parsing {type}: {e}", file=sys.stderr)
            # 解析失败，返回原始结构以供调试
            return {"type": type, "value": value, "error": str(e)}
    else:
        # 我们不知道这个类型，按原样返回
        return {"type": type, "value": value, "note": "Unknown type, not deserialized"}


def recursive_deserializer(node: object) -> object:
    """
    递归遍历字典或列表，查找并替换所有 {type, value} 结构。
    """
    if isinstance(node, dict):
        # 检查它是否是我们要解析的 {type, value} 结构
        type_name = node.get('type')
        value = node.get('value')
        
        if type_name and value and type_name in PB_TYPE_MAP and isinstance(value, str):
            # 这是一个我们认识的 {type, value} 对。
            # "提取 value" 并替换当前节点
            return deserialize_typed_message(type_name, base64.b64decode(value))
        else:
            # 这是一个普通字典，递归遍历它的所有值
            return {key: recursive_deserializer(value) for key, value in node.items()}

    elif isinstance(node, list):
        # 这是一个列表，递归遍历它的所有项
        return [recursive_deserializer(item) for item in node]
    
    else:
        # 基本类型（int, str, bool...），直接返回
        return node
    