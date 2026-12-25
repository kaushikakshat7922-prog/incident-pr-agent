import json
import redis

r = redis.Redis(host="localhost", port=6379, decode_responses=True, socket_timeout=10)

print("Worker started! Waiting for bugs on bug_queue...")

while True:
    result = r.blpop("bug_queue", timeout=5)
    if not result:
        continue

    _, raw_data = result
    bug = json.loads(raw_data)

    for attempt in range(1, 4):
        try:
            if "crash" in bug["error_message"].lower():
                raise RuntimeError("Simulated crash!")

            print(f"[DONE] Fixed bug {bug['delivery_id']} in {bug['repo_name']} on attempt {attempt}")
            break
        except Exception as e:
            print(f"[RETRY {attempt}/3] Failed {bug['delivery_id']}: {e}")
            if attempt == 3:
                bug["last_error"] = str(e)
                r.rpush("failed_bugs", json.dumps(bug))
                print(f"[DLQ] Moved {bug['delivery_id']} to failed_bugs")