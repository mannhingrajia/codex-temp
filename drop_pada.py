import redis

redis_inst = redis.Redis(
    host="127.0.0.1",
    port=6379,
    decode_responses=True,
    socket_keepalive=True,
    health_check_interval=30,
)

redis_inst.set("dropping_pada", "True")
print(f"set to {redis_inst.get('dropping_pada')}")
