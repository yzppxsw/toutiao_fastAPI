from fastapi import APIRouter,Depends, HTTPException,Query
from sqlalchemy.ext.asyncio import  AsyncSession
from utils.auth import get_current_user
from models.users import User
from config.db_config import get_db
from utils.response import success_response
from crud.history import add_history_news, get_history,delete_history_news,clear_history_list
from schemas.history import HistoryAddRequest
from starlette import status

router=APIRouter(prefix="/api/history",tags=["history"])

@router.post("/add")
async def add_history(data: HistoryAddRequest,user:User=Depends(get_current_user),db:AsyncSession=Depends(get_db)):
    history=await add_history_news(db,user.id,data.news_id)
    return success_response(message="添加成功",data=history)

@router.get("/list")
async def get_history_list(page:int=Query(1),page_size:int=Query(10,ge=10,le=100),user:User=Depends(get_current_user),db:AsyncSession=Depends(get_db)):
    rows,total=await get_history(db,user.id,page,page_size)
    has_more=total>page*page_size
    history_list=[
    {
        "id": row[0].id,
        "historyId": row[2],
        "title": row[0].title,
        "description": row[0].description,
        "image": row[0].image,
        "author": row[0].author,
        "publishTime": row[0].publish_time,
        "categoryId": row[0].category_id,
        "views": row[0].views,
        "viewTime": row[1]
    } for row in rows]
    return success_response(message="获取成功",data={"list":history_list,"total":total,"hasMore":has_more})

@router.delete("/delete/{history_id}")
async def delete_history(history_id:int,user:User=Depends(get_current_user),db:AsyncSession=Depends(get_db)):
    success=await delete_history_news(db,user.id,history_id)
    if not success:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail="历史记录不存在")
    return success_response(message="删除成功")

@router.delete("/clear")
async def clear_history(user:User=Depends(get_current_user),db:AsyncSession=Depends(get_db)):
    success=await clear_history_list(db,user.id)
    if not success:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail="历史记录不存在")
    return success_response(message="删除成功")
