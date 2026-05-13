from fastapi import APIRouter, Depends, HTTPException, Query
from models.users import User
from config.db_config import get_db
from crud.favorite import add_news_favorite, clear_favorite_list, delete_news_favorite, is_news_favorite,get_favorite_list
from schemas.favorite import FavoriteAddRequest, FavoriteCheckResponse, FavoriteListResponse
from utils.auth import get_current_user
from sqlalchemy.ext.asyncio import AsyncSession
from utils.response import success_response
from starlette import status

router = APIRouter(prefix="/api/favorite",tags=["favorite"])

@router.get("/check")
async def check_favorite(news_id:int=Query(...,alias="newsId"),user:User=Depends(get_current_user),db:AsyncSession=Depends(get_db)):
    is_favorite=await is_news_favorite(db,user.id,news_id)
    return success_response(message="检查收藏成功",data=FavoriteCheckResponse(is_favorite=is_favorite))

@router.post("/add")
async def add_favorite(data:FavoriteAddRequest,user:User=Depends(get_current_user),db:AsyncSession=Depends(get_db)):
    favorite=await add_news_favorite(db,user.id,data.news_id)
    return success_response(message="添加收藏成功",data=favorite)

@router.delete("/remove")
async def remove_favorite(news_id:int=Query(...,alias="newsId"),user:User=Depends(get_current_user),db:AsyncSession=Depends(get_db)):
    result=await delete_news_favorite(db,user.id,news_id)
    if not result:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail="收藏不存在")
    return success_response(message="删除收藏成功")

@router.get("/list")
async def get_favoritelist(page:int=Query(1,ge=1),page_size:int=Query(10,ge=1,le=100,alias="pageSize"),user:User=Depends(get_current_user),db:AsyncSession=Depends(get_db)):
    rows,total=await get_favorite_list(db,user.id,page,page_size)
    favorite_list=[{**news.__dict__,"favorite_time":favorite_time,"favorite_id":favorite_id} for news,favorite_time,favorite_id in rows]
    has_more=total>page*page_size
    data=FavoriteListResponse(list=favorite_list,total=total,hasMore=has_more)
    return success_response(message="获取收藏列表成功",data=data)

@router.delete("/clear")
async def clear_favoritelist(user:User=Depends(get_current_user),db:AsyncSession=Depends(get_db)):
    total=await clear_favorite_list(db,user.id)
    return success_response(message=f"成功清空{total}条收藏")
        