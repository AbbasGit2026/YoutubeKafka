import os
import json
import time
import random
from confluent_kafka import Producer

KAFKA_BROKER = os.getenv("KAFKA_BOOTSTRAP_SERVERS", "localhost:9092")
TOPIC = os.getenv("KAFKA_TOPIC", "watch_events")
NUM_USERS = int(os.getenv("NUM_USERS", "500"))
EPS = int(os.getenv("EVENTS_PER_SECOND", "50"))

def main():
    producer = Producer({'bootstrap.servers': KAFKA_BROKER})
    print(f"Starting producer: {EPS} events/sec to {TOPIC} on {KAFKA_BROKER}")
    
    sleep_time = 1.0 / EPS

    while True:
        # Simulate a user watching a portion of a video (1 to 15 seconds)
        user_id = f"user_{random.randint(1, NUM_USERS)}"
        duration = random.randint(1, 15)
        
        event = {
            "user_id": user_id,
            "watch_duration_seconds": duration,
            "timestamp": int(time.time())
        }
        
        # Send to Kafka (user_id as key ensures same user goes to same partition)
        producer.produce(
            topic=TOPIC, 
            key=user_id, 
            value=json.dumps(event).encode('utf-8')
        )
        producer.poll(0)
        print(event)
        time.sleep(sleep_time)

if __name__ == "__main__":
    main()
