"""
uvicorn web服务的启动入口

1. 定义FastAPI
2. 定义路由
3. 启动web服务

"""
import  uvicorn

if __name__ == '__main__':

    uvicorn.run("atguigu.app.app:app", host="0.0.0.0", port=8001)
