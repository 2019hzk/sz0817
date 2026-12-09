"""
创建和管理FastApi实例对象
"""

from fastapi import FastAPI
from  atguigu.app.routers import  hello




app = FastAPI()
app.include_router(hello.router)
