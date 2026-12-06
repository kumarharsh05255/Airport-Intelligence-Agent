
import json

import requests
import streamlit as st


# Load airport reference data.
with open("airports.json", "r", encoding="utf-8") as file:
    airports = json.load(file)


st.set_page_config(
    page_title="Airport Intelligence Agent",
    page_icon="✈️",
    layout="wide",
)


# Sidebar
with st.sidebar:
    airport_options = {
        f"{airport['code']} · {airport['city']}": airport
        for airport in airports
    }

    selected_airport_name = st.selectbox(
        "Select Airport",
        list(airport_options.keys()),
    )

    selected_airport = airport_options[selected_airport_name]

    st.divider()

    selected_section = st.radio(
        "Dashboard",
        [
            "Overview",
            "Flight Disruptions",
            "Passenger Assistance",
        ],
    )


airport_code = selected_airport["code"]
airport_name = selected_airport["name"]
airport_city = selected_airport["city"]


# Dashboard section configuration.
section_config = {
    "Overview": (
        f"Give me a complete current briefing for {airport_code}, "
        "including flights, weather, and recent airport news."
    ),
    "Flight Disruptions": (
        f"Are there any current flight delays, cancellations, "
        f"or disruptions at {airport_code}?"
    ),
    "Passenger Assistance": (
        f"Help me with passenger assistance at {airport_code}. "
        "Include relevant travel, airport, and hotel information if needed."
    ),
}


# Main dashboard.
st.title("Airport Intelligence Agent")
st.caption(selected_section)

st.markdown(f"""
### {airport_code} — {airport_name}

📍 {airport_city}, India
""")

st.divider()

# Agent input.
st.subheader("Ask the Airport Agent")

query = st.text_area(
    "Question",
    placeholder=section_config[selected_section],
    height=100,
    label_visibility="collapsed",
)

if st.button("🔎 Ask Agent", type="primary"):

    if not query.strip():
        st.warning("Please enter a question.")

    else:
        full_query = (
            f"Selected airport: {airport_code} "
            f"({airport_name}, {airport_city}, India).\n\n"
            f"Dashboard section: {selected_section}\n\n"
            f"User question: {query}"
        )

        with st.spinner("Agent is researching..."):
            try:
                response = requests.post(
                    "http://127.0.0.1:8000/ask",
                    json={"query": full_query},
                    timeout=120,
                )

                response.raise_for_status()
                st.session_state["agent_result"] = response.json()

            except requests.exceptions.ConnectionError:
                st.error("Could not connect to the backend. Make sure FastAPI is running.")

            except requests.exceptions.Timeout:
                st.error("Request timed out. The agent may still be processing.")

            except requests.exceptions.RequestException as e:
                st.error(f"Backend request failed: {e}")

            except ValueError:
                st.error("The backend returned an invalid response.")


# Display agent response.
if "agent_result" in st.session_state:

    result = st.session_state["agent_result"]

    st.divider()
    st.subheader("Agent Response")

    if result.get("answer"):
        st.markdown(result["answer"])

    sources = result.get("sources", [])

    if sources:
        st.subheader("📚 Sources Used")

        source_labels = {
            "flight_status": "✈️ Flight Status",
            "weather": "🌦️ Weather",
            "airport_news": "📰 Airport News",
            "web_search": "🔎 Web Search",
            "hotel_search": "🏨 Hotel Search",
            "current_datetime": "🕐 Current Date & Time",
        }

        st.markdown(
            " · ".join(source_labels.get(source, source) for source in sources)
        )
