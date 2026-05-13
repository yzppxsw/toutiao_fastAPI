from fastapi import FastAPI, HTTPException, Request
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from starlette import status
import traceback
from utils.exceprtion import DEBUG_MODE, http_exception_handler, sqlalchemy_error_handler, general_exception_handler, integrity_error_handler



def register_exception_handlers(app: FastAPI):
    """注册异常处理函数"""
    #子类在前  父类在后  具体在前  抽象在后
    app.add_exception_handler(HTTPException, http_exception_handler) #业务
    app.add_exception_handler(IntegrityError, integrity_error_handler) # 数据完整约束
    app.add_exception_handler(SQLAlchemyError, sqlalchemy_error_handler)  # 数据库错误
    app.add_exception_handler(Exception, general_exception_handler)   # 通用异常

