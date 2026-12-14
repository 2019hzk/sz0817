import asyncio
import redis.asyncio as redis

CHANNEL = "test_channel"


async def subscriber():
    """订阅者：负责接收消息"""
    r = redis.Redis(host="192.168.200.138", port=6379, decode_responses=True)
    pubsub = r.pubsub()  # 获取pubsub对象
    await pubsub.subscribe(CHANNEL)  # 注册通道
    print(f"【订阅者】已成功订阅频道: {CHANNEL}")

    async for message in pubsub.listen():  # 订阅者从通道中获取数据（异步生成器对象，一直监听这个通道有没有数据，有数据就获取出来，没有数据就等）

        if message["type"] == "message":
            data = message["data"]
            print(f"【订阅者】收到消息: {data}")
            if data == "QUIT":
                break

    # 释放资源
    await pubsub.aclose()
    await r.aclose()


async def publisher():
    """发布者：负责发送消息"""
    r = redis.Redis(host="192.168.200.138", port=6379, decode_responses=True)
    await asyncio.sleep(1)  # 为了让订阅者携程任务先执行（先注册通道、以及订阅通道）

    for i in range(1, 4):
        msg = f"Hello Redis 你好 {i}"
        print(f"【发布者】发送: {msg}")
        await r.publish(CHANNEL, msg)   # 发给谁，发什么了
        await asyncio.sleep(1)          # 为了日志好看

    # 发送退出指令
    await r.publish(CHANNEL, "QUIT")
    await r.aclose()    # 关闭redis客户端


async def main():
    # 同时并发运行订阅者和发布者
    await asyncio.gather(subscriber(), publisher())


if __name__ == "__main__":
    asyncio.run(main())
