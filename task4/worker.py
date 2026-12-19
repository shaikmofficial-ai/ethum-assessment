import requests
import time
import random

from database import get_pending_events, update_event

FORWARD_URL = "https://httpbin.org/status/200"
MAX_ATTEMPTS = 5

def process_next_event():
    event = get_pending_events()

    if event is None:
        return False

    event_id = event["id"]

    if event["attempts"] >= MAX_ATTEMPTS:
        update_event(
            event_id,
            "failed",
            event["attempts"],
            "Attempts limit reached"
        )

        return True

    attempts = event["attempts"] + 1

    update_event(
        event_id,
        "pendind",
        attempts,
        event["last_error"]
    )

    try:
        response = requests.post(
            FORWARD_URL,
            json = {
                "id" : event_id,
                "type" : event["type"],
                "payload": event["payload"]
            },
            timeout = 5
        )

        if 200 <= response.status_code < 300:
            update_event(
                event_id,
                "delivered",
                attempts
            )

            print(f"{event_id} delivered on attempt {attempts}")
            return True

        error = f"HTTP {response.status_code}"

    except requests.RequestException as e:
        error = str(e)

    if attempts >= MAX_ATTEMPTS:
        update_event(
            event_id,
            "failed",
            attempts,
            error
        )
        print(f"{event_id} permanently failed")
    else:
        delay = 2 **(attempts-1) +random.uniform(0,1)
        next_attempt = time.time() +delay
        update_event(
            event_id,
            "pending",
            attempts,
            error,
            next_attempt
        )

        print(f"{event_id} retrying in {delay:.2f} seconds")

    return True

def run_worker(stop_event):

    print("Background worker started")

    while not stop_event.is_set():

        try:
            processed = process_next_event()

            if not processed:
                stop_event.wait(1)

        except Exception as error:
            print("Worker error:", error)
            stop_event.wait(1)

    print("Background worker stopped")