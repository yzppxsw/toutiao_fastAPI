import json
from typing import Any
import redis.asyncio as redis

REDIS_HOST = "localhost"
REDIS_PORT = 6379
REDIS_DB = 0

redis_client = redis.Redis(
    host=REDIS_HOST,
    port=REDIS_PORT,
    db=REDIS_DB,
    decode_responses=True,
)

#读取字符串
async def get_cache(key: str):
    #return await redis_client.get(key)
    try:
        return await redis_client.get(key)
    except Exception as e:
        print(f"获取缓存失败: {e}")
        return None
    
async def get_json_cache(key: str):
    try:
        data=await redis_client.get(key)
        if data:
            return json.loads(data)
        return None
    except Exception as e:
        print(f"获取 JSON 缓存失败: {e}")
        return None
    
async def set_cache(key: str,value: Any,expire: int=60):
    try:
        if isinstance(value,(dict,list)):
            value=json.dumps(value,ensure_ascii=False)  # 字典或列表转换为 JSON 字符串,中文正常保存
        await redis_client.set(key,value,ex=expire)
        return True
    except Exception as e:
        print(f"设置缓存失败: {e}")
        return False