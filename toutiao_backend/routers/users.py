from fastapi import APIRouter,Depends,HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from schemas.users import UserChangePasswordRequest, UserRequest, UserInfoResponse, UserAuthResponse, UserUpdateRequest
from config.db_config import get_db
from crud import users
from starlette import status
from utils.response import success_response
from utils.auth import get_current_user
from models.users import User


router =APIRouter(prefix="/api/user",tags=["users"])

@router.post("/register")
async def register(user_data:UserRequest,db:AsyncSession=Depends(get_db)):
    #注册逻辑: 验证用户是否存在->创建用户->返回token->响应结果
    #验证用户是否存在
    existing_user=await users.get_user_by_username(db,user_data.username)
    if existing_user:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail="用户名已存在")
    #创建用户
    user=await users.create_user(db,user_data)
    #生成token
    token=await users.create_token(db,user.id)
#     return {
#         "code": 200,
#         "message": "注册成功",
#         "data": {
#             "token": token,
#             "userInfo": {
#                 "id": user.id,
#                 "username": user.username,
#                 "nickname": user.nickname,
#                 "bio": user.bio,
#                 "avatar": user.avatar
#         }
#     }
# }
    response_data=UserAuthResponse(token=token,user_info=UserInfoResponse.model_validate(user))
    return success_response(message="注册成功",data=response_data)

@router.post("/login")
async def login_user(login_data:UserRequest,db:AsyncSession=Depends(get_db)): 
    #进入请求->验证用户是否存在->验证密码->返回token->响应结果
    user = await users.authenticate_user(db,login_data.username,login_data.password)
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,detail="用户名或密码错误")
    #生成token
    token=await users.create_token(db,user.id)
    response_data=UserAuthResponse(token=token,user_info=UserInfoResponse.model_validate(user))
    return success_response(message="登录成功",data=response_data)

#查token查用户->封装crud方法->整合成工具函数->路由导入使用:依赖注入
@router.get("/info")
async def get_user_info(user:User=Depends(get_current_user)):
    return success_response(message="获取用户信息成功",data=UserInfoResponse.model_validate(user))

#修改用户信息: 验证token->更新(用户输入的数据)->响应结果
@router.put("/update")
async def update_user_info(user_data:UserUpdateRequest,user:User=Depends(get_current_user),db:AsyncSession=Depends(get_db)):
    #更新用户信息
    update_user=await users.update_user(db,user.username,user_data)
    if not update_user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail="用户不存在")
    return success_response(message="更新用户信息成功",data=UserInfoResponse.model_validate(update_user))

@router.put("/password")
async def change_password(password_data:UserChangePasswordRequest,user:User=Depends(get_current_user),db:AsyncSession=Depends(get_db)):
    success=await users.change_password(db,user,password_data)
    if not success:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,detail="旧密码不正确")
    return success_response(message="密码更新成功")
    
