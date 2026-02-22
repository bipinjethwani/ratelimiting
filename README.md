
# ratelimiting

This project is based on uv python package manager.
It's utilizing FastAPI with uvicorn, pydantic to auto-validate the request & response.

This project implements SlidingWindow based stricter rate limiting.

It records timestamps (deque), the ones outside of the sliding window would be dropped (time.monotonic()) and for reminaining the count or deque len will be used to check if more requests can allowed.

Since there could be clients which may got dormat, we can use some clean-up, and tie it up with FastAPI server startup




## Run
```
uv sync
uv run uvicorn main:app --reload
```


## curl requests
```

curl http://localhost:8000/allow/bipin
{"detail":"Client not registered"}


curl -X POST http://localhost:8000/clients \
-H "Content-Type: application/json" \
-d '{"clientId": "bipin", "limitPerMinute": 2}'
              

curl -X POST http://localhost:8000/clients \
-H "Content-Type: application/json" \
-d '{"clientId": "xyz", "limitPerMinute": 5}'



curl http://localhost:8000/allow/bipin
curl http://localhost:8000/allow/xyz    

{"allowed":true}%  





% curl http://localhost:8000/allow/xyz      
{"allowed":true}%  

```