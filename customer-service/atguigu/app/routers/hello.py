
from fastapi import  APIRouter

router = APIRouter(tags=["测试使用后"])

@router.get("/hello")
async  def  hello_test():
    return "hello world"