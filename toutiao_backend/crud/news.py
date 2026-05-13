from fastapi.encoders import jsonable_encoder
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select,func,update
from models.news import Category,News
from cache.news_cache import get_cache_category, get_cache_news_list,set_cache_category, set_cache_news_list
from schemas.base import NewsItemBase

async def get_categories(db:AsyncSession,skip:int=0,limit:int=100):
    #缓存获取
    cached_categories=await get_cache_category()
    if cached_categories:
        return cached_categories
    #查询数据库
    stmt = select(Category).offset(skip).limit(limit)
    result=await db.execute(stmt)
    category_list=result.scalars().all()
    #将查询结果转换为 JSON 格式,写入缓存
    if category_list:
        category_list=category_list=jsonable_encoder(category_list)
        await set_cache_category(category_list)
    #缓存返回
    return category_list

async def get_news_list(db:AsyncSession,category_id:int,skip:int=0,limit:int=10):
    #缓存获取
    #skip=(页码-1)*每页数量->页码=skip//limit + 1
    page=skip//limit+1
    cached_news_list=await get_cache_news_list(category_id,page,limit)
    if cached_news_list:
        return [News(**item) for item in cached_news_list]
    #查询指定分类下的新闻
    stmt=select(News).where(News.category_id==category_id).offset(skip).limit(limit)
    result=await db.execute(stmt)
    news_list=result.scalars().all()
    #将查询结果转换为 JSON 格式,写入缓存
    if news_list:
        new_data=[NewsItemBase.model_validate(item).model_dump(mode='json',by_alias=False) for item in news_list]
        await set_cache_news_list(category_id,page,limit,new_data)
    #缓存返回
    return news_list

async def get_news_count(db:AsyncSession,category_id:int):
    #查询指定分类下的新闻数量
    stmt=select(func.count(News.id)).where(News.category_id==category_id)
    result=await db.execute(stmt)
    return result.scalar_one()  #返回单个结果

async def get_news_detail(db:AsyncSession,news_id:int):
    #查询指定新闻详情
    stmt=select(News).where(News.id==news_id)
    result=await db.execute(stmt)
    return result.scalar_one_or_none()

async def increase_news_views(db:AsyncSession,news_id:int):
    #增加指定新闻的浏览量
    stmt=update(News).where(News.id==news_id).values(views=News.views+1)
    result = await db.execute(stmt)
    await db.commit()
    #检查是否真的更新数据库
    return result.rowcount>0

async def get_related_news(db:AsyncSession,news_id:int,category_id:int,limit:int=5):
    #查询指定新闻所属分类下的其他新闻
    stmt=select(News).where(
        News.category_id==category_id,
        News.id!=news_id
        ).order_by(
        News.views.desc(),
        News.publish_time.desc()
       ).offset(0).limit(limit)
    result=await db.execute(stmt)
    related_news = result.scalars().all()
    # return result.scalars().all()
    return [{"id":new_detail.id,
            "title":new_detail.title,
            "content":new_detail.content,
            "image":new_detail.image,
            "author":new_detail.author,
            "publishTime":new_detail.publish_time,
            "categoryId":new_detail.category_id,
            "views":new_detail.views} 
        for new_detail in related_news]
