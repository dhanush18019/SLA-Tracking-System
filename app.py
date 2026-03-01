import streamlit as st
import sqlite3
from datetime import datetime

# -----------------------
# Database Connection
# -----------------------
conn = sqlite3.connect('sla_tracking.db', check_same_thread=False)
c = conn.cursor()

# Create table if not exists
c.execute('''
CREATE TABLE IF NOT EXISTS tickets (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT,
    created_time TEXT,
    resolved_time TEXT,
    sla_hours INTEGER,
    status TEXT
)
''')
conn.commit()

st.title("SLA Tracking System")
st.subheader("Service Level Agreement Monitoring")

# -----------------------
# Add New Ticket
# -----------------------
st.header("Create New Ticket")

title = st.text_input("Ticket Title")
sla_hours = st.number_input("SLA Time (in Hours)", min_value=1, step=1)

if st.button("Create Ticket"):
    created_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    c.execute(
        "INSERT INTO tickets (title, created_time, resolved_time, sla_hours, status) VALUES (?, ?, ?, ?, ?)",
        (title, created_time, None, sla_hours, "Open")
    )
    conn.commit()
    st.success("Ticket Created Successfully!")

# -----------------------
# Resolve Ticket
# -----------------------
st.header("Resolve Ticket")

tickets = c.execute("SELECT * FROM tickets WHERE status='Open'").fetchall()

if tickets:
    ticket_dict = {f"{t[0]} - {t[1]}": t[0] for t in tickets}
    selected_ticket = st.selectbox("Select Ticket", list(ticket_dict.keys()))

    if st.button("Resolve Ticket"):
        ticket_id = ticket_dict[selected_ticket]
        resolved_time = datetime.now()

        ticket_data = c.execute(
            "SELECT created_time, sla_hours FROM tickets WHERE id=?",
            (ticket_id,)
        ).fetchone()

        created_time = datetime.strptime(ticket_data[0], "%Y-%m-%d %H:%M:%S")
        sla_hours = ticket_data[1]

        resolution_diff = (resolved_time - created_time).total_seconds() / 3600

        status = "Met" if resolution_diff <= sla_hours else "Violated"

        c.execute(
            "UPDATE tickets SET resolved_time=?, status=? WHERE id=?",
            (resolved_time.strftime("%Y-%m-%d %H:%M:%S"), status, ticket_id)
        )
        conn.commit()

        st.success(f"Ticket Resolved. SLA {status}!")
else:
    st.info("No Open Tickets Available")

# -----------------------
# Display All Tickets
# -----------------------
st.header("All Tickets")

all_tickets = c.execute("SELECT * FROM tickets").fetchall()

if all_tickets:
    for ticket in all_tickets:
        st.markdown(f"""
**Ticket ID:** {ticket[0]}  
**Title:** {ticket[1]}  
**Created Time:** {ticket[2]}  
**Resolved Time:** {ticket[3]}  
**SLA Hours:** {ticket[4]}  
**SLA Status:** {ticket[5]}  
---
""")
else:
    st.warning("No tickets found.")
