

from dataclasses import dataclass, field
import threading
import time
from typing import Deque


WINDOW_SIZE_SECONDS = 30

@dataclass
class ClientBucket:
    lock: threading.Lock = field(default_factory=threading.Lock)
    limitPerMinute: int = field(default=0)
    timestamps: Deque[float] = field(default_factory=Deque)
    last_seen: float = field(default_factory=time.monotonic)
    


class InMemoryRateLimiter:
    def __init__(self):
        self._lock: threading.Lock = threading.Lock()
        self._client_buckets: dict[str, ClientBucket] = {}


    def register_client(self, clientId: str, limitPerMinute: int):
        with self._lock:
            if clientId not in self._client_buckets:
                self._client_buckets[clientId] = ClientBucket(limitPerMinute=limitPerMinute, last_seen=time.monotonic())
                print(f"Registered new client: {clientId} with limit: {limitPerMinute} requests/minute")
            else:
                self._client_buckets[clientId].last_seen = time.monotonic()
                self._client_buckets[clientId].limitPerMinute = limitPerMinute
                print(f"Updated client: {clientId} with new limit: {limitPerMinute} requests/minute")


    def is_client_registered(self, clientId: str) -> bool:
        with self._lock:
            return clientId in self._client_buckets


    def allow_request(self, client_id: str) -> bool:

        with self._lock:
            bucket = self._client_buckets.get(client_id)
            if not bucket:
                return False # Clients should be registered before making requests

        with bucket.lock:
            now = time.monotonic()
            bucket.last_seen = now

            # This is to drop the entries which are older than the window size
            while bucket.timestamps and bucket.timestamps[0] <= now - WINDOW_SIZE_SECONDS:
                bucket.timestamps.popleft()

            if len(bucket.timestamps) < bucket.limitPerMinute:
                bucket.timestamps.append(now)
                return True
            else:
                return False

    def cleanup_inactive_clients(self, inactivity_threshold_seconds: int = 2*WINDOW_SIZE_SECONDS):
        with self._lock:
            now = time.monotonic()
            inactive_clients = [client_id for client_id, bucket in self._client_buckets.items() if now - bucket.last_seen > inactivity_threshold_seconds]
            for client_id in inactive_clients:
                del self._client_buckets[client_id]
                print(f"Cleaned up inactive client: {client_id}")
