from fastapi import FastAPI
from routers import news,users,favorite,history
from fastapi.middleware.cors import CORSMiddleware
from utils.exception_handlers import register_exception_handlers

app = FastAPI()

#注册异常处理器
register_exception_handlers(app)

@app.get("/")
async def root():
    return {"msg":"Hello World"}

# 允许所有来源访问
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],     # 允许所有来源访问
    allow_credentials=True,  # 允许携带凭证
    allow_methods=["*"],     # 允许所有请求方法
    allow_headers=["*"],     # 允许所有请求头
)



app.include_router(news.router)  #将news路由添加到FastAPI应用中 挂载路由/注册路由
app.include_router(users.router)  #将users路由添加到FastAPI应用中 挂载路由/注册路由
app.include_router(favorite.router)  #将favorite路由添加到FastAPI应用中 挂载路由/注册路由
app.include_router(history.router)  #将history路由添加到FastAPI应用中 挂载路由/注册路由