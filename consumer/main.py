import os
import json
import redis
from confluent_kafka import Consumer

KAFKA_BROKER = os.getenv("KAFKA_BOOTSTRAP_SERVERS", "localhost:9092")
TOPIC = os.getenv("KAFKA_TOPIC", "watch_events")
GROUP_ID = os.getenv("KAFKA_GROUP_ID", "watch-aggregators")
REDIS_HOST = os.getenv("REDIS_HOST", "localhost")
REDIS_PORT = int(os.getenv("REDIS_PORT", "6379"))

def main():
    r = redis.Redis(host=REDIS_HOST, port=REDIS_PORT, decode_responses=True)
    
    consumer = Consumer({
        'bootstrap.servers': KAFKA_BROKER,
        'group.id': GROUP_ID,
        'auto.offset.reset': 'earliest'
    })
    
    consumer.subscribe([TOPIC])
    print(f"Consumer started, listening to {TOPIC}...")

    try:
        while True:
            msg = consumer.poll(1.0)
            if msg is None or msg.error():
                continue
            
            # Parse event
            event = json.loads(msg.value().decode('utf-8'))
            user_id = event['user_id']
            duration = event['watch_duration_seconds']
            
            # Aggregate in Redis: Increment user's total watch time in a Redis Hash
            total_time = r.hincrby("user_watch_times", user_id, duration)
            print(f"Processed {user_id}: +{duration}s (Total: {total_time}s)")
            
    except KeyboardInterrupt:
        pass
    finally:
        consumer.close()

if __name__ == "__main__":
    main()
