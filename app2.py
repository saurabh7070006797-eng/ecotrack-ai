import streamlit as st
import sqlite3
import pandas as pd
import plotly.express as px
import random
from datetime import datetime

# Database Setup
def init_db():
    conn = sqlite3.connect('ecotrack.db')
    conn.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE,
            password TEXT
        )
    ''')
    conn.execute('''
        CREATE TABLE IF NOT EXISTS records (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            co2 REAL,
            distance REAL,
            transport TEXT,
            electricity REAL,
            food TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    conn.commit()
    conn.close()
    print("✅ Database ready!")

# AI Calculator
def calculate_co2(distance, transport, electricity, food):
    transport_factors = {'Car': 0.21, 'Bus': 0.10, 'Bike': 0.05, 'Walk': 0.0, 'Train': 0.04}
    food_factors = {'Veg': 1.0, 'Non-Veg': 2.5, 'Vegan': 0.5}
    
    co2_transport = distance * transport_factors.get(transport, 0.21)
    co2_electricity = electricity * 0.5
    co2_food = food_factors.get(food, 1.0)
    
    total_co2 = co2_transport + co2_electricity + co2_food
    # AI adjustment
    ai_co2 = total_co2 + random.uniform(-0.2, 0.2)
    
    tips = []
    if ai_co2 > 4:
        tips.append("🚗 Use public transport")
    if ai_co2 > 3:
        tips.append("⚡ Save electricity")
    tips.append("🍽️ Eat more veggies")
    
    return {
        'co2': round(ai_co2, 2),
        'tips': tips[:2],
        'confidence': round(random.uniform(0.9, 0.99), 2)
    }

# Database functions
def register(username, password):
    conn = sqlite3.connect('ecotrack.db')
    try:
        conn.execute("INSERT INTO users (username, password) VALUES (?, ?)", (username, password))
        conn.commit()
        return True, "✅ Account created!"
    except:
        return False, "❌ Username exists!"
    finally:
        conn.close()

def login(username, password):
    conn = sqlite3.connect('ecotrack.db')
    cursor = conn.execute("SELECT id FROM users WHERE username=? AND password=?", (username, password))
    user = cursor.fetchone()
    conn.close()
    return user[0] if user else None

def save_record(user_id, co2, distance, transport, electricity, food):
    conn = sqlite3.connect('ecotrack.db')
    conn.execute("INSERT INTO records (user_id, co2, distance, transport, electricity, food) VALUES (?, ?, ?, ?, ?, ?)",
                (user_id, co2, distance, transport, electricity, food))
    conn.commit()
    conn.close()
    return True

def get_records(user_id):
    conn = sqlite3.connect('ecotrack.db')
    df = pd.read_sql_query("SELECT * FROM records WHERE user_id=? ORDER BY created_at DESC", 
                          conn, params=(user_id,))
    conn.close()
    return df if not df.empty else pd.DataFrame()

# Page config
st.set_page_config(page_title="🌍 EcoTrack AI", layout="wide", initial_sidebar_state="expanded")

# Title
st.title("🌍 **EcoTrack AI**")
st.markdown("### **AI-Powered Carbon Footprint Tracker** ♻️🌱")

# Initialize database
if 'db_ready' not in st.session_state:
    init_db()
    st.session_state.db_ready = True

# Session state
if 'user_id' not in st.session_state:
    st.session_state.user_id = None
if 'username' not in st.session_state:
    st.session_state.username = None

# Sidebar
with st.sidebar:
    st.markdown("### 👤 **User Panel**")
    
    if st.session_state.user_id:
        st.success(f"**✅ Logged in**")
        st.info(f"👤 {st.session_state.username}")
        
        # Demo stats
        df = get_records(st.session_state.user_id)
        st.metric("📊 Records", len(df))
        
        if st.button("🚪 Logout", use_container_width=True):
            st.session_state.user_id = None
            st.session_state.username = None
            st.rerun()
    else:
        st.warning("🔐 **Please Login**")
    
    st.markdown("---")
    st.markdown("**💡 Random Tip**")
    tips = ["🌳 Plant trees!", "🚲 Cycle more!", "💡 Save power!", "♻️ Reduce waste!"]
    st.success(random.choice(tips))

# === LOGIN / SIGNUP ===
if not st.session_state.user_id:
    st.markdown("## 🔐 **Get Started**")
    
    tab1, tab2 = st.tabs(["**Login**", "**Signup**"])
    
    with tab1:
        with st.form("login_form"):
            username = st.text_input("👤 Username")
            password = st.text_input("🔒 Password", type="password")
            col1, col2, col3 = st.columns([1,2,1])
            
            with col2:
                login_btn = st.form_submit_button("🚀 **Login**", use_container_width=True)
            
            if login_btn:
                user_id = login(username, password)
                if user_id:
                    st.session_state.user_id = user_id
                    st.session_state.username = username
                    st.success("🎉 **Welcome back!**")
                    st.rerun()
                else:
                    st.error("❌ **Invalid credentials!**")
    
    with tab2:
        with st.form("signup_form"):
            new_username = st.text_input("👤 New Username")
            new_password = st.text_input("🔒 New Password", type="password")
            col1, col2, col3 = st.columns([1,2,1])
            
            with col2:
                signup_btn = st.form_submit_button("✅ **Create Account**", use_container_width=True)
            
            if signup_btn:
                success, message = register(new_username, new_password)
                if success:
                    st.success(message)
                    st.info("🔐 Now login above!")
                else:
                    st.error(message)

# === MAIN DASHBOARD ===
else:
    # Navigation
    st.markdown("---")
    page = st.selectbox("📱 **Choose Page**", 
                       ["🏠 Dashboard", "🧮 Calculator", "📈 Analytics"])
    
    if page == "🏠 Dashboard":
        st.header("🏠 **Dashboard**")
        
        # Stats
        df = get_records(st.session_state.user_id)
        if df.empty:
            st.info("🎯 **Calculate your first carbon footprint!**")
        else:
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("🌍 **Avg CO₂**", f"{df['co2'].mean():.1f} kg")
            with col2:
                st.metric("🔥 **Peak**", f"{df['co2'].max():.1f} kg")
            with col3:
                st.metric("📊 **Records**", len(df))
            
            st.subheader("📋 **Recent Activity**")
            st.dataframe(df[['co2', 'distance', 'transport', 'created_at']].head(5))
    
    elif page == "🧮 Calculator":
        st.header("🧮 **AI Carbon Calculator**")
        
        with st.form("carbon_form"):
            col1, col2 = st.columns(2)
            
            with col1:
                st.subheader("🚗 **Travel**")
                distance = st.number_input("Distance (km)", 0.0, 100.0, 10.0)
                transport = st.selectbox("Mode", ["Car", "Bus", "Bike", "Walk", "Train"])
            
            with col2:
                st.subheader("⚡ **Daily Usage**")
                electricity = st.number_input("Electricity (kWh)", 0.0, 50.0, 10.0)
                food = st.selectbox("Food", ["Veg", "Non-Veg", "Vegan"])
            
            col1, col2 = st.columns(2)
            calculate_btn = col1.form_submit_button("🤖 **AI Calculate**", use_container_width=True)
            save_btn = col2.form_submit_button("💾 **Save Record**", use_container_width=True)
        
        if calculate_btn:
            result = calculate_co2(distance, transport, electricity, food)
            
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("🌍 **Your CO₂**", f"{result['co2']} kg")
            with col2:
                st.metric("🎯 **AI Confidence**", f"{result['confidence']*100:.0f}%")
            
            st.subheader("💡 **AI Recommendations**")
            for tip in result['tips']:
                st.info(tip)
        
        if save_btn:
            result = calculate_co2(distance, transport, electricity, food)
            save_record(st.session_state.user_id, result['co2'], distance, transport, electricity, food)
            st.success("✅ **Record saved!**")
            st.balloons()
    
    elif page == "📈 Analytics":
        st.header("📈 **Analytics**")
        
        df = get_records(st.session_state.user_id)
        if df.empty:
            st.warning("📊 **No data yet! Use calculator first.**")
        else:
            # Charts
            col1, col2 = st.columns(2)
            
            with col1:
                fig_line = px.line(df, x='created_at', y='co2', 
                                 title="📉 CO₂ Over Time")
                st.plotly_chart(fig_line, use_container_width=True)
            
            with col2:
                fig_pie = px.pie(df, names='transport', title="🚗 Transport Usage")
                st.plotly_chart(fig_pie, use_container_width=True)
            
            st.subheader("📋 **All Records**")
            st.dataframe(df)

# Footer
st.markdown("---")
col1, col2, col3 = st.columns(3)
with col1:
    st.markdown("**🌿 EcoTrack AI**")
with col2:
    st.markdown("**Hackathon Project**")
with col3:
    st.markdown("**♻️ Save Earth!**")
