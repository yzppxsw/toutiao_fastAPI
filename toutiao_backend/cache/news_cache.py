#新闻分类的读取和写入
from typing import Any, Dict, List, Optional

from config.cache_conf import get_json_cache, set_cache


CATEGORY_KEY="news:category"
NEWS_LIST_PREFIX="news_list:"

async def get_cache_category():
    return await get_json_cache(CATEGORY_KEY)

async def set_cache_category(data:List[Dict[str,Any]],expire: int=3600):
    return await set_cache(CATEGORY_KEY,data,expire)

async def set_cache_news_list(category_id:Optional[int],page:int,size:int,new_list:List[Dict[str,Any]],expire: int=3600):
    category_part=category_id if category_id is not None else "all"
    key=f"{NEWS_LIST_PREFIX}{category_part}:{page}:{size}"
    await set_cache(key,new_list,expire)

async def get_cache_news_list(category_id:Optional[int],page:int,size:int):
    category_part=category_id if category_id is not None else "all"
    key=f"{NEWS_LIST_PREFIX}{category_part}:{page}:{size}"
    return await get_json_cache(key)