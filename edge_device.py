# edge_device.py
import asyncio, json, random, time, argparse, os
from azure.iot.device.aio import IoTHubDeviceClient

CONN_STR = os.environ.get("IOT_CONN", "")

async def send_telemetry(client, pattern="normal", rate=1):
    print(f"Simulateur demarre (pattern={pattern})")
    while True:
        if pattern == "anomaly":
            vibration = round(random.uniform(6.5, 10.0), 2)
            temperature = round(random.uniform(88.0, 100.0), 2)
        else:
            vibration = round(random.uniform(1.0, 5.5), 2)
            temperature = round(random.uniform(55.0, 80.0), 2)
        payload = {"deviceId": "robot-01",
                   "vibration": vibration,
                   "temperature": temperature,
                   "ts": time.strftime("%Y-%m-%dT%H:%M:%SZ",
                   time.gmtime())}
        await client.send_message(json.dumps(payload))
        print(f" Envoye : v={vibration}, t={temperature}")
        await asyncio.sleep(1.0 / rate)

async def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--pattern", default="normal",
                        choices=["normal", "anomaly"])
    parser.add_argument("--rate", type=float, default=1.0)
    args = parser.parse_args()
    client = IoTHubDeviceClient.create_from_connection_string(CONN_STR)
    await client.connect()
    try:
        await send_telemetry(client, args.pattern, args.rate)
    except KeyboardInterrupt:
        print("\nArret.")
    finally:
        await client.disconnect()

if __name__ == "__main__":
    asyncio.run(main())
