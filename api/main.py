import os
import redis
from fastapi import FastAPI, HTTPException

REDIS_HOST = os.getenv("REDIS_HOST", "localhost")
REDIS_PORT = int(os.getenv("REDIS_PORT", "6379"))

app = FastAPI(title="Watch Time Aggregation API")
r = redis.Redis(host=REDIS_HOST, port=REDIS_PORT, decode_responses=True)

@app.get("/")
def read_root():
    return {"status": "ok", "message": "API is running"}

@app.get("/users/{user_id}")
def get_user_watch_time(user_id: str):
    time = r.hget("user_watch_times", user_id)
    if time is None:
        raise HTTPException(status_code=404, detail="User not found or no watch data")
    return {"user_id": user_id, "total_watch_time_seconds": int(time)}

@app.get("/stats/top10")
def get_top_10_watchers():
    # Fetch all users (Fine for tutorials, careful in massive production datasets)
    all_users = r.hgetall("user_watch_times")
    
    # Sort by watch time descending
    sorted_users = sorted(all_users.items(), key=lambda item: int(item[1]), reverse=True)
    
    top_10 = [{"user_id": k, "total_watch_time": int(v)} for k, v in sorted_users[:10]]
    return {"top_10_users": top_10}
