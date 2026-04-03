import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import sqlite3
import json
from openai import OpenAI
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Initialize OpenAI (add your API key to .env file)
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# Database setup
@st.cache_resource
def init_db():
    conn = sqlite3.connect('ecotrack.db')
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS entries (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id TEXT,
            type TEXT,
            amount REAL,
            co2 REAL,
            date TEXT,
            note TEXT
        )
    ''')
    c.execute('''
        CREATE TABLE IF NOT EXISTS users (
            user_id TEXT PRIMARY KEY,
            total_co2 REAL DEFAULT 0,
            streak INTEGER DEFAULT 0,
            level INTEGER DEFAULT 1,
            badges TEXT DEFAULT '[]'
        )
    ''')
    conn.commit()
    return conn

# Initialize app
st.set_page_config(
    page_title="EcoTrack AI",
    page_icon="🌍",
    layout="wide",
    initial_sidebar_state="expanded"
)

def local_css():
    st.markdown("""
    <style>
    .main-header { font-size: 3rem; color: #2E7D32; text-align: center; margin-bottom: 2rem; }
    .metric-card { background: linear-gradient(135deg, #4CAF50, #45a049); color: white; padding: 1rem; border-radius: 15px; }
    .tip-card { background: linear-gradient(135deg, #E8F5E8, #C8E6C9); border-left: 5px solid #4CAF50; }
    .track-card { background: white; border-radius: 15px; box-shadow: 0 4px 6px rgba(0,0,0,0.1); }
    .stButton > button { background: linear-gradient(45deg, #4CAF50, #45a049); color: white; border-radius: 25px; border: none; }
    </style>
    """, unsafe_allow_html=True)

local_css()

class EcoTrackAI:
    def __init__(self):
        self.conn = init_db()
        self.user_id = st.session_state.get('user_id', f"user_{hash(str(datetime.now()))}")
        if 'user_id' not in st.session_state:
            st.session_state.user_id = self.user_id
        
    def get_ai_tip(self, daily_data):
        """Get personalized AI eco-tip"""
        try:
            prompt = f"""
            User daily carbon data: {json.dumps(daily_data, indent=2)}
            Provide ONE practical, actionable tip to reduce their carbon footprint.
            Keep it positive, specific, and under 100 characters.
            """
            response = client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[{"role": "user", "content": prompt}],
                max_tokens=60
            )
            return response.choices[0].message.content.strip()
        except:
            return "🌱 Try one meatless meal today - saves ~2kg CO₂!"

    def add_entry(self, entry_type, amount, note=""):
        """Add carbon tracking entry"""
        co2_factors = {
            'food': 2.5, 'transport': 0.2, 'energy': 0.5, 
            'shopping': 1.0, 'waste': 0.3
        }
        co2 = float(amount) * co2_factors.get(entry_type, 1.0)
        
        c = self.conn.cursor()
        c.execute(
            "INSERT INTO entries (user_id, type, amount, co2, date, note) VALUES (?, ?, ?, ?, ?, ?)",
            (self.user_id, entry_type, amount, co2, datetime.now().isoformat(), note)
        )
        self.conn.commit()
        return co2

    def get_daily_data(self):
        """Get today's entries"""
        today = datetime.now().date()
        df = pd.read_sql_query(
            "SELECT * FROM entries WHERE user_id=? AND date(date) = ?",
            self.conn, params=[self.user_id, str(today)]
        )
        return df if not df.empty else pd.DataFrame()

    def get_weekly_data(self):
        """Get last 7 days data"""
        week_ago = (datetime.now() - timedelta(days=7)).date()
        df = pd.read_sql_query(
            "SELECT date(date) as day, SUM(co2) as daily_co2 FROM entries "
            "WHERE user_id=? AND date(date) >= ? GROUP BY date(date) ORDER BY day",
            self.conn, params=[self.user_id, str(week_ago)]
        )
        return df

# Initialize app
app = EcoTrackAI()

# Header
st.markdown('<h1 class="main-header">🌍 EcoTrack AI</h1>', unsafe_allow_html=True)
st.markdown("### Track your carbon footprint • Get AI insights • Save the planet!")

# Sidebar
with st.sidebar:
    st.header("👤 Profile")
    st.metric("Your ID", app.user_id[:8])
    st.button("🔄 New Session", on_click=lambda: st.rerun())

# Main Dashboard
col1, col2, col3 = st.columns(3)

with col1:
    daily_df = app.get_daily_data()
    daily_total = daily_df['co2'].sum() if not daily_df.empty else 0
    st.markdown(f"""
    <div class="metric-card">
        <h3>Today's Footprint</h3>
        <h1>{daily_total:.1f}kg</h1>
        <p>CO₂ emitted</p>
    </div>
    """, unsafe_allow_html=True)

with col2:
    avg_daily = 3.5  # Global average
    st.markdown(f"""
    <div class="metric-card">
        <h3>vs Average</h3>
        <h1>{daily_total-avg_daily:+.1f}kg</h1>
        <p>{'🎉 Better!' if daily_total < avg_daily else '💪 Keep going!'}</p>
    </div>
    """, unsafe_allow_html=True)

with col3:
    weekly_df = app.get_weekly_data()
    weekly_total = weekly_df['daily_co2'].sum() if not weekly_df.empty else 0
    st.markdown(f"""
    <div class="metric-card">
        <h3>This Week</h3>
        <h1>{weekly_total:.1f}kg</h1>
        <p>CO₂ total</p>
    </div>
    """, unsafe_allow_html=True)

# Charts Row
col1, col2 = st.columns(2)

with col1:
    if not daily_df.empty:
        fig_pie = px.pie(
            daily_df, values='co2', names='type',
            title="Today's Breakdown",
            color_discrete_sequence=['#FF6B6B', '#4ECDC4', '#45B7D1', '#96CEB4', '#FFEAA7']
        )
        fig_pie.update_traces(textposition='inside', textinfo='percent+label')
        st.plotly_chart(fig_pie, use_container_width=True)
    else:
        st.info("👆 Log your first entry above!")

with col2:
    if not weekly_df.empty:
        fig_line = px.line(
            weekly_df, x='day', y='daily_co2',
            title="7-Day Trend",
            markers=True
        )
        fig_line.update_traces(line_color='#4CAF50', line_width=3)
        st.plotly_chart(fig_line, use_container_width=True)
    else:
        st.info("Track daily to see your progress! 📈")

# AI Eco Tip
st.markdown("---")
with st.container():
    col1, col2 = st.columns([3,1])
    with col1:
        st.markdown('<div class="tip-card"><h3>🤖 AI Eco Tip</h3></div>', unsafe_allow_html=True)
        tip = app.get_ai_tip(daily_df.to_dict('records') if not daily_df.empty else {})
        st.markdown(f'<div class="tip-card" style="padding: 1.5rem;"><p style="font-size: 1.2rem;">{tip}</p></div>', unsafe_allow_html=True)
    with col2:
        st.button("🎲 New Tip", on_click=lambda: st.rerun())

# Track New Entry
st.markdown("---")
st.markdown('<h3 style="color: #2E7D32;">➕ Quick Track</h3>', unsafe_allow_html=True)

col1, col2, col3, col4 = st.columns(4)

track_types = ['food', 'transport', 'energy', 'shopping']
icons = ['🍽️', '🚗', '⚡', '🛍️']
for i, (track_type, icon) in enumerate(zip(track_types, icons)):
    with st.columns(1)[0] if i < 2 else st.columns(1)[0]:
        if st.button(f"{icon} {track_type.title()}", key=f"btn_{track_type}"):
            st.session_state.selected_type = track_type
            st.rerun()

if 'selected_type' in st.session_state:
    st.markdown('<div class="track-card" style="padding: 2rem; margin: 1rem 0;">', unsafe_allow_html=True)
    col1, col2 = st.columns(2)
    
    with col1:
        amount = st.number_input(
            "Amount", min_value=0.1, max_value=100.0, 
            value=1.0, step=0.1,
            label_visibility="collapsed"
        )
        note = st.text_input("Note (optional)")
    
    with col2:
        st.markdown(f"### {st.session_state.selected_type.title()}")
        st.markdown(f"**CO₂ Preview:** {amount * {'food':2.5,'transport':0.2,'energy':0.5,'shopping':1.0}[st.session_state.selected_type]:.2f}kg")
    
    col1, col2 = st.columns(2)
    if col1.button("✅ Log Entry", use_container_width=True):
        co2 = app.add_entry(st.session_state.selected_type, amount, note)
        st.success(f"✅ Added! +{co2:.2f}kg CO₂")
        st.balloons()
        del st.session_state.selected_type
        st.rerun()
    
    if col2.button("❌ Cancel"):
        del st.session_state.selected_type
        st.rerun()
    st.markdown('</div>', unsafe_allow_html=True)

# Recent Entries
st.markdown("---")
st.markdown('<h3 style="color: #2E7D32;">📋 Recent Entries</h3>', unsafe_allow_html=True)

recent_df = pd.read_sql_query(
    "SELECT * FROM entries WHERE user_id=? ORDER BY date DESC LIMIT 10",
    app.conn, params=[app.user_id]
)

if not recent_df.empty:
    for _, row in recent_df.iterrows():
        with st.container():
            col1, col2, col3 = st.columns([1, 3, 2])
            with col1:
                st.markdown(f"**{row['type'].title()}**")
            with col2:
                st.caption(row['note'] or f"{row['amount']} units")
            with col3:
                st.markdown(f"<span style='color: #FF6B6B; font-weight: bold;'>{row['co2']:.2f}kg</span>", unsafe_allow_html=True)
else:
    st.info("No entries yet. Start tracking above! 🌱")

# Footer
st.markdown("---")
st.markdown("*Made with ❤️ for the planet • Data stored locally • OpenAI-powered insights*")
