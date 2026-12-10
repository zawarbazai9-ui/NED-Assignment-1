"""Streamlit UI for the Mini Ticket Tracker starter repo."""

import os
from datetime import datetime

import httpx
import streamlit as st

API_URL = os.getenv("API_URL", "http://127.0.0.1:8000")


def format_created_at(created_at):
    if not created_at:
        return "Unknown"

    try:
        parsed = datetime.fromisoformat(created_at.replace("Z", "+00:00"))
        if parsed.tzinfo is not None:
            parsed = parsed.astimezone()
        return parsed.strftime("%b %d, %Y at %I:%M %p")
    except (AttributeError, TypeError, ValueError):
        return str(created_at)


st.set_page_config(page_title="Mini Ticket Tracker", layout="centered")
st.title("Mini Ticket Tracker")

with st.form("create_ticket"):
    st.subheader("New Ticket")
    title = st.text_input("Title", placeholder="Add PATCH endpoint for ticket status")
    description = st.text_area("Description", placeholder="Optional context")
    priority = st.selectbox("Priority", options=["low", "medium", "high"], index=1)
    submitted = st.form_submit_button("Create Ticket")

    if submitted:
        try:
            resp = httpx.post(
                f"{API_URL}/tickets",
                json={"title": title, "description": description, "priority": priority},
                timeout=5.0,
            )
            if resp.status_code == 201:
                st.success("Ticket created.")
            else:
                st.error(f"Error ({resp.status_code}): {resp.text}")
        except httpx.HTTPError as exc:
            st.error(f"API request failed: {exc}")

st.subheader("All Tickets")
filter_status = st.selectbox(
    "Filter by status",
    options=["all", "open", "in_progress", "done"],
    key="filter_status",
)
filter_priority = st.selectbox(
    "Filter by priority",
    options=["all", "low", "medium", "high"],
    key="filter_priority",
)

filters = {
    key: value
    for key, value in (("status", filter_status), ("priority", filter_priority))
    if value != "all"
}
try:
    list_resp = httpx.get(f"{API_URL}/tickets", params=filters, timeout=5.0)
    list_resp.raise_for_status()
    tickets = list_resp.json()
except httpx.HTTPError as exc:
    st.warning(f"Could not load tickets from {API_URL}: {exc}")
    tickets = []

if not tickets:
    st.info("No tickets match the selected filters.")
else:
    for ticket in tickets:
        st.markdown(
            f"**#{ticket['id']} {ticket['title']}** | priority: `{ticket['priority']}` | status: `{ticket['status']}`"
        )
        st.caption(f"Created: {format_created_at(ticket.get('created_at'))}")
        if ticket["description"]:
            st.caption(ticket["description"])

        status_options = ["open", "in_progress", "done"]
        current_status = ticket["status"]
        try:
            status_index = status_options.index(current_status)
        except ValueError:
            status_index = 0

        new_status = st.selectbox(
            "Status",
            options=status_options,
            index=status_index,
            key=f"status_{ticket['id']}",
        )
        if st.button("Update Status", key=f"update_status_{ticket['id']}"):
            try:
                resp = httpx.patch(
                    f"{API_URL}/tickets/{ticket['id']}",
                    json={"status": new_status},
                    timeout=5.0,
                )
                if resp.status_code == 200:
                    st.rerun()
                else:
                    st.error(f"Error ({resp.status_code}): {resp.text}")
            except httpx.HTTPError as exc:
                st.error(f"API request failed: {exc}")

        if st.button("Delete Ticket", key=f"delete_ticket_{ticket['id']}"):
            try:
                resp = httpx.delete(
                    f"{API_URL}/tickets/{ticket['id']}",
                    timeout=5.0,
                )
                if resp.status_code in (200, 204):
                    st.rerun()
                else:
                    st.error(f"Error ({resp.status_code}): {resp.text}")
            except httpx.HTTPError as exc:
                st.error(f"API request failed: {exc}")
