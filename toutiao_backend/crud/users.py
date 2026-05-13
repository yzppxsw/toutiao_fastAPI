from fastapi import HTTPException
from scipy import stats
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select,update
from starlette import status
from models.users import User
from schemas.users import UserChangePasswordRequest, UserRequest, UserUpdateRequest
from utils import security
import uuid
from datetime import datetime,timedelta
from models.users import UserToken


async def get_user_by_username(db: AsyncSession, username: str):
    stmt =select(User).where(User.username == username)
    result= await db.execute(stmt)
    return result.scalar_one_or_none()

async def create_user(db: AsyncSession,userdata:UserRequest):
    #先密码加密->add
    hassed_password = security.get_hash_password(userdata.password)
    user=User(username=userdata.username,password=hassed_password)
    db.add(user)
    await db.commit()
    await db.refresh(user) #刷新用户信息，确保密码已加密存储
    return user

# 生成 Token
async def create_token(db: AsyncSession, user_id: int):
    # 生成 Token + 设置过期时间 → 查询数据库当前用户是否有 Token → 有：更新；没有：添加
    token = str(uuid.uuid4())
    expires_at = datetime.now() + timedelta(days=7)
    query = select(UserToken).where(UserToken.user_id == user_id)
    result = await db.execute(query)
    user_token = result.scalar_one_or_none()

    if user_token:
        user_token.token = token
        user_token.expires_at = expires_at
    else:
        user_token = UserToken(user_id=user_id, token=token, expires_at=expires_at)
        db.add(user_token)
        await db.commit()

    return token
async def authenticate_user(db:AsyncSession,username:str,password:str):
    user=await get_user_by_username(db,username)
    if not user:
        return None
    elif not security.verify_password(password,user.password):
        return None
    return user


#根据token查询用户:验证token->查询用户
async def get_user_by_token(db: AsyncSession, token: str):
    stmt = select(UserToken).where(UserToken.token == token)
    result = await db.execute(stmt)
    db_token = result.scalar_one_or_none()
    
    if not db_token or db_token.expires_at < datetime.now():
        return None
    
    query=select(User).where(User.id == db_token.user_id)
    result= await db.execute(query)
    return result.scalar_one_or_none()

async def update_user(db: AsyncSession, username: str, user_data: UserUpdateRequest):
    user=await get_user_by_username(db,username)
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail="用户不存在")
    query=update(User).where(User.username == username).values(**user_data.model_dump(exclude_unset=True, exclude_none=True))
    result= await db.execute(query)
    if result.rowcount == 0:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail="用户不存在")
    else:
        await db.commit()
    await db.refresh(user)
    update_user=await get_user_by_username(db,username)
    return update_user

#修改密码:验证旧密码->新密码加密->更新用户密码->返回用户信息
async def change_password(db: AsyncSession, user:User, password_data: UserChangePasswordRequest):
    if not security.verify_password(password_data.old_password,user.password):
        return False
    hashed_new_password = security.get_hash_password(password_data.new_password)
    user.password=hashed_new_password
    db.add(user)
    await db.commit()
    await db.refresh(user)
    return True
