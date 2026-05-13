from sqlalchemy import delete, func, select
from sqlalchemy.ext.asyncio import AsyncSession
from models.favorite import Favorite
from models.news import News


async def is_news_favorite(db: AsyncSession,user_id:int,news_id:int):
    query=select(Favorite).where(Favorite.user_id==user_id,Favorite.news_id==news_id)
    result=await db.execute(query)
    is_favorite=result.scalar_one_or_none()
    return is_favorite is not None

async def add_news_favorite(db: AsyncSession,user_id:int,news_id:int):
    favorite=Favorite(user_id=user_id,news_id=news_id)
    db.add(favorite)
    await db.commit()
    await db.refresh(favorite)
    return favorite

async def delete_news_favorite(db: AsyncSession,user_id:int,news_id:int):
    query=delete(Favorite).where(Favorite.user_id==user_id,Favorite.news_id==news_id)
    result=await db.execute(query)
    await db.commit()
    return result.rowcount>0

async def get_favorite_list(db: AsyncSession,user_id:int,page:int=1,page_size:int=10):
    #总量+收藏的新闻列表(连表查询+分页查询)
    count_query=select(func.count()).where(Favorite.user_id==user_id)
    count_result=await db.execute(count_query)
    total=count_result.scalar_one()

    #连表查询join() + 排序orderby() + 分页查询limit()+offset() 
    #select(查询主体,字段别名).join(联合查询的模型类,关联条件)
    #别名:Favorite.created_at.label("favorite_time")
    query=select(News,Favorite.created_at.label("favorite_time"),Favorite.id.label("favorite_id")).join(Favorite,Favorite.news_id == News.id).where(Favorite.user_id==user_id).order_by(Favorite.created_at.desc()).offset((page-1)*page_size).limit(page_size)
    result=await db.execute(query)
    rows=result.all()
    return rows,total
   
async def clear_favorite_list(db: AsyncSession,user_id:int):
    #删除收藏
    query=delete(Favorite).where(Favorite.user_id==user_id)
    result=await db.execute(query)
    await db.commit()
    return result.rowcount or 0