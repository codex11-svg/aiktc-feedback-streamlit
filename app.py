import streamlit as st
import sqlite3
from datetime import datetime

# Initialize database and tables
def init_db():
    conn = sqlite3.connect('database.db')
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS feedback (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            message TEXT NOT NULL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    c.execute('''
        CREATE TABLE IF NOT EXISTS tickets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            query TEXT NOT NULL,
            status TEXT DEFAULT 'In Process',
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            updated_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    conn.commit()
    conn.close()

init_db()

st.set_page_config(page_title="AIKTC Anonymous Feedback", page_icon="📝", layout="wide")

st.title("📝 AIKTC Anonymous Feedback System")
st.markdown("Submit your feedback or queries anonymously. Your identity remains protected.")

# Feedback submission form
st.header("Anonymous Feedback")
with st.form("feedback_form"):
    feedback_message = st.text_area("Write your feedback here:", "", height=100)
    submitted_feedback = st.form_submit_button("Submit Feedback")

if submitted_feedback:
    if feedback_message.strip():
        conn = sqlite3.connect('database.db')
        c = conn.cursor()
        c.execute("INSERT INTO feedback (message, created_at) VALUES (?, ?)", (feedback_message, datetime.now().strftime('%Y-%m-%d %H:%M:%S')))
        conn.commit()
        conn.close()
        st.success("✅ Feedback submitted successfully!")
    else:
        st.error("❌ Please enter some feedback before submitting.")

# Display submitted feedback messages
st.header("View Submitted Feedback")
conn = sqlite3.connect('database.db')
c = conn.cursor()
c.execute("SELECT id, message, created_at FROM feedback ORDER BY created_at DESC")
feedbacks = c.fetchall()
conn.close()

if feedbacks:
    for fb in feedbacks:
        fid, message, created_at = fb
        with st.expander(f"Feedback #{fid} (Submitted: {created_at})"):
            st.write(message)
else:
    st.write("No feedback submitted yet.")

# Ticket submission form
st.header("Submit a Ticket/Query")
with st.form("ticket_form"):
    ticket_query = st.text_area("Write your query here:", "", height=100)
    submitted_ticket = st.form_submit_button("Submit Ticket")

if submitted_ticket:
    if ticket_query.strip():
        conn = sqlite3.connect('database.db')
        c = conn.cursor()
        c.execute("INSERT INTO tickets (query, created_at, updated_at) VALUES (?, ?, ?)", (ticket_query, datetime.now().strftime('%Y-%m-%d %H:%M:%S'), datetime.now().strftime('%Y-%m-%d %H:%M:%S')))
        conn.commit()
        conn.close()
        st.success("✅ Ticket submitted successfully!")
    else:
        st.error("❌ Please enter a query before submitting.")

# View and update tickets (for staff/admin)
st.header("View and Update Tickets")
conn = sqlite3.connect('database.db')
c = conn.cursor()
c.execute("SELECT id, query, status, created_at, updated_at FROM tickets ORDER BY created_at DESC")
tickets = c.fetchall()
conn.close()

if tickets:
    st.markdown("**Current Tickets:**")
    for ticket in tickets:
        id, query, status, created_at, updated_at = ticket
        with st.expander(f"Ticket #{id} - {status} (Created: {created_at})"):
            st.write(f"**Query:** {query}")
            st.write(f"Last Updated: {updated_at}")
            new_status = st.selectbox("Update Status:", ["In Process", "Completed"], index=["In Process", "Completed"].index(status), key=f"status_{id}")
            if st.button("Update", key=f"update_{id}"):
                conn = sqlite3.connect('database.db')
                c = conn.cursor()
                c.execute("UPDATE tickets SET status = ?, updated_at = ? WHERE id = ?", (new_status, datetime.now().strftime('%Y-%m-%d %H:%M:%S'), id))
                conn.commit()
                conn.close()
                st.success("✅ Status updated!")
                st.experimental_rerun()
else:
    st.write("No tickets submitted yet.")

st.markdown("---")
st.markdown("*This platform is for anonymous submissions to improve AIKTC College. All data is handled securely.*")
