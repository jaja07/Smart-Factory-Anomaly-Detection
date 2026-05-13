import json, time, logging, os, uuid
import requests
from azure.cosmos import CosmosClient
import azure.functions as func

ML_ENDPOINT = os.environ["ML_ENDPOINT_URI"]
ML_KEY      = os.environ["ML_ENDPOINT_KEY"]
COSMOS_URI  = os.environ["COSMOS_URI"]
COSMOS_KEY  = os.environ["COSMOS_KEY"]

cosmos_client = CosmosClient(COSMOS_URI, COSMOS_KEY)
container = cosmos_client.get_database_client("factory") \
    .get_container_client("events")

def classify(vibration, temperature):
    payload = json.dumps({"vibration": vibration,
                          "temperature": temperature})
    headers = {"Authorization": f"Bearer {ML_KEY}",
               "Content-Type": "application/json"}
    t0 = time.monotonic()
    response = requests.post(ML_ENDPOINT, data=payload,
                             headers=headers, timeout=10)
    latency = round((time.monotonic() - t0) * 1000, 1)
    result = response.json()
    result["latency_ms"] = latency
    return result

def main(events: func.EventHubEvent) -> None:
    for event in events:
        try:
            data = json.loads(event.get_body().decode())
            result = classify(data["vibration"], data["temperature"])
            label = result.get("label", "UNKNOWN")
            logging.info(f"label={label}, latency={result.get('latency_ms')}ms")
            container.create_item(body={
                "id": str(uuid.uuid4()),
                "deviceId": data.get("deviceId", "unknown"),
                "vibration": data["vibration"],
                "temperature": data["temperature"],
                "label": label,
                "latency_ms": result.get("latency_ms", -1),
                "ts": data.get("ts", "")
            })
        except Exception as e:
            logging.error(f"Erreur : {e}")
