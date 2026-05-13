# dashboard.py
import streamlit as st
from azure.cosmos import CosmosClient
import os, time, pandas as pd

COSMOS_URI = os.environ.get("COSMOS_URI", "")
COSMOS_KEY = os.environ.get("COSMOS_KEY", "")

st.set_page_config(page_title="Factory Monitor")
st.title("Smart Factory --- Monitoring Temps Reel")

client = CosmosClient(COSMOS_URI, COSMOS_KEY)
container = client.get_database_client("factory") \
    .get_container_client("events")

placeholder = st.empty()
while True:
    items = list(container.query_items(
        query="SELECT TOP 50 * FROM c ORDER BY c._ts DESC",
        enable_cross_partition_query=True))
    if items:
        df = pd.DataFrame(items)[
            ["deviceId","vibration","temperature",
             "label","latency_ms","ts"]]
        with placeholder.container():
            c1, c2, c3 = st.columns(3)
            c1.metric("OK",
                      sum(1 for i in items if i.get("label")=="OK"))
            c2.metric("WARNING",
                      sum(1 for i in items if i.get("label")=="WARNING"))
            c3.metric("CRITICAL",
                      sum(1 for i in items if i.get("label")=="CRITICAL"))
            st.dataframe(df, use_container_width=True)
    time.sleep(2)
    st.rerun()
