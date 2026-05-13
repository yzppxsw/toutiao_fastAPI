from fastapi import Header,Depends,HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from starlette import status
from config.db_config import get_db
from crud.users import get_user_by_token

#整合 根据token查询用户，返回用户
async def get_current_user(authorization: str=Header(...,alias="Authorization"),db: AsyncSession=Depends(get_db)):
    #兼容 "Bearer xxxxx" 和 "xxxxx" 两种格式
    token = authorization.split(" ")
    token = token[1] if len(token) > 1 else token[0]
    user=await get_user_by_token(db,token)
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,detail="令牌无效或过期")
    return user

