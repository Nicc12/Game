import streamlit as st
from streamlit_gsheets import GSheetsConnection
import pandas as pd
import random

# --- CONFIG & CONNECTION ---
st.set_page_config(page_title="Math Adventure", page_icon="⚔️")
conn = st.connection("gsheets", type=GSheetsConnection)

# --- INITIALIZE SESSION STATE ---
if 'points' not in st.session_state:
    # 1. ATTEMPT TO LOAD FROM GOOGLE SHEETS
    try:
        existing_data = conn.read(worksheet="Stats", usecols=[0, 1, 2])
        if not existing_data.empty:
            last_save = existing_data.iloc[-1]
            st.session_state.points = int(last_save['points'])
            st.session_state.health = int(last_save['health'])
            st.session_state.solved_today = int(last_save['solved'])
        else:
            raise Exception("No data")
    except:
        # Fallback to defaults
        st.session_state.points = 0
        st.session_state.health = 5
        st.session_state.solved_today = 0
    
    st.session_state.current_prob = None
    st.session_state.mode = "addition"

# --- PERSISTENCE LOGIC (Save Function) ---
def save_to_sheets():
    # Prepares a new row of data
    new_row = pd.DataFrame([{
        "points": st.session_state.points,
        "health": st.session_state.health,
        "solved": st.session_state.solved_today
    }])
    # In a real app, you would append or update; for this, we update the main stats row
    conn.update(worksheet="Stats", data=new_row)
    st.toast("Progress Saved to Cloud!", icon="☁️")

# --- UI & HUD ---
col1, col2 = st.columns(2)
with col1:
    st.metric("Total Points", st.session_state.points)
with col2:
    hearts = "❤️" * st.session_state.health + "🖤" * (5 - st.session_state.health)
    st.write(f"Health\n# {hearts}")

# --- GAMEPLAY & MATH LOGIC ---
# (Uses your existing logic for problem generation and checking)
if st.session_state.current_prob is None:
    # Generate problem logic...
    pass

# --- SAVE BUTTON ---
if st.button("💾 SAVE PROGRESS"):
    save_to_sheets()
