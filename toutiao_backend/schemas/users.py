from pydantic import BaseModel, Field, ConfigDict
from typing import Optional

class UserRequest(BaseModel):
    username: str
    password: str

class UserInfoBase(BaseModel):
 """
 ⽤户信息基础数据模型
 """
 nickname: Optional[str] = Field(None, max_length=50, description="昵称")
 avatar: Optional[str] = Field(None, max_length=255, description="头像URL")
 gender: Optional[str] = Field(None, max_length=10, description="性别")
 bio: Optional[str] = Field(None, max_length=500, description="个⼈简介")

class UserInfoResponse(UserInfoBase):
    id: int
    username: str

    #模型类配置
    model_config=ConfigDict(
        populate_by_name=True, #alias/字段名兼容
        from_attributes=True,  #允许从ORM模型中获取字段值
    )

class UserAuthResponse(BaseModel):
    token: str
    user_info: UserInfoResponse=Field(...,alias="userInfo")

    #模型类配置
    model_config=ConfigDict(
        populate_by_name=True, #alias/字段名兼容
        from_attributes=True,  #允许从ORM模型中获取字段值
    )

#更新用户信息
class UserUpdateRequest(BaseModel):
    nickname: Optional[str] = Field(None, max_length=50, description="昵称")
    avatar: Optional[str] = Field(None, max_length=255, description="头像URL")
    gender: Optional[str] = Field(None, max_length=10, description="性别")
    bio: Optional[str] = Field(None, max_length=500, description="个⼈简介")
    phone: Optional[str] = Field(None, max_length=20, description="手机号")

class UserChangePasswordRequest(BaseModel):
    old_password: str=Field(...,description="旧密码",alias="oldPassword")
    new_password: str=Field(...,min_length=6,description="新密码",alias="newPassword")
    