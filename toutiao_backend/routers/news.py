from fastapi import APIRouter,Depends,Query,HTTPException
from crud import news
from sqlalchemy.ext.asyncio import AsyncSession
from config.db_config import get_db


#创建APIRouter实例
router = APIRouter(prefix="/api/news",tags=["news"])  #prefix:路由前缀,tags:路由标签

#接口实现
#1.模块化路由 -> API接口规范文档
#2.定义模型类 -> 数据库表（数据库设计文档）
#3.在curd文件夹里创建文件，封装数据库方法
#4.路由处理函数中调用crud封装好的方法，响应结果


@router.get("/categories")
async def get_categories(skip:int=0,limit:int=100,db:AsyncSession=Depends(get_db)):
    categories = await news.get_categories(db,skip,limit)
    return {
        "code":200,
        "message":"获取新闻分类成功",
        "data":categories
    }

@router.get("/list")
async def get_news(
    categoryId: int=Query(...,alias="categoryId"),  #alias:别名
    page: int=1,
    pageSize: int=Query(10,le=100,alias="pageSize"),
    db: AsyncSession=Depends(get_db)
):
    offset=(page-1)*pageSize
    news_list = await news.get_news_list(db,categoryId,offset,pageSize)
    total = await news.get_news_count(db,categoryId)
    has_more = (offset+len(news_list))<total
    return{
        "code":200,
        "message":"success",
        "data":{
            "list":news_list,
            "total":total,
            "hasMore":has_more
        }
    }

@router.get("/detail")
async def get_news_detail(news_id:int=Query(...,alias="id"),db:AsyncSession=Depends(get_db)):
    #获取新闻详情 + 浏览量+1 + 相关推荐
    new_detail = await news.get_news_detail(db,news_id)
    if not new_detail:
        raise HTTPException(status_code=404,detail="新闻不存在")
    #增加浏览量
    view_res=await news.increase_news_views(db,news_id)
    if not view_res:
        raise HTTPException(status_code=404,detail="新闻不存在")
    related_news = await news.get_related_news(db,news_id,new_detail.category_id)
    return {
        "code":200,
        "message":"success",
        "data":{
            "id":new_detail.id,
            "title":new_detail.title,
            "content":new_detail.content,
            "image":new_detail.image,
            "author":new_detail.author,
            "publishTime":new_detail.publish_time,
            "categoryId":new_detail.category_id,
            "views":new_detail.views,
            "relatedNews":related_news
        }
    }