import streamlit as st
from streamlit_lottie import st_lottie
import requests
from database import *
from ai_model import SimpleCarbonAI
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime
import random

# Initialize
init_db()
ai_model = SimpleCarbonAI()

# Page config
st.set_page_config(page_title="🌍 EcoTrack AI", layout="wide", page_icon="🌱")

# Custom CSS
st.markdown("""
<style>
    [data-testid="stSidebar"] {background-color: #E8F5E8;}
    .metric {background: linear-gradient(45deg, #4CAF50, #81C784);}
</style>
""", unsafe_allow_html=True)

# Load animation
@st.cache_data
def load_lottie():
    try:
        return {"url": "https://assets2.lottiefiles.com/packages/lf20_jcikwtux.json"}
    except:
        return None

# Session state
if 'user_id' not in st.session_state:
    st.session_state.user_id = None
if 'username' not in st.session_state:
    st.session_state.username = None

# Header
st.title("🌍 *EcoTrack AI* - Save the Planet! 🌱")
st.markdown("---")

# Sidebar
with st.sidebar:
    st.header("👤 *User Panel*")
    
    if st.session_state.user_id:
        st.success(f"✅ Logged in as *{st.session_state.username}*")
        st.info(f"📊 Records: {get_stats(st.session_state.user_id)['count']}")
        
        if st.button("🚪 Logout"):
            st.session_state.user_id = None
            st.session_state.username = None
            st.rerun()
    else:
        st.info("🔐 Please Login/Signup")
    
    # Random tip
    tips = ["🌳 Plant a tree!", "🚲 Cycle today!", "💡 Save electricity!", "♻️ Reduce waste!"]
    st.success(random.choice(tips))

# Authentication Pages
if not st.session_state.user_id:
    tab1, tab2 = st.tabs(["🔐 Login", "➕ Signup"])
    
    with tab1:
        with st.form("login"):
            username = st.text_input("Username")
            password = st.text_input("Password", type="password")
            if st.form_submit_button("Login"):
                success, result = login_user(username, password)
                if success:
                    st.session_state.user_id = result
                    st.session_state.username = username
                    st.success("✅ Login successful!")
                    st.rerun()
                else:
                    st.error("❌ Wrong credentials!")
    
    with tab2:
        with st.form("signup"):
            new_user = st.text_input("New Username")
            new_pass = st.text_input("New Password", type="password")
            if st.form_submit_button("Create Account"):
                success, msg = register_user(new_user, new_pass)
                if success:
                    st.success(msg)
                else:
                    st.error(msg)

# Main Dashboard (Only for logged-in users)
else:
    # Navigation
    page = st.selectbox("Go to", ["📊 Dashboard", "🧮 Calculator", "📈 Analytics"])
    
    if page == "📊 Dashboard":
        st.header("📊 *Your Eco Dashboard*")
        
        # Stats cards
        stats = get_stats(st.session_state.user_id)
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("🌍 Average CO₂", f"{stats['avg']} kg/day")
        with col2:
            st.metric("🔥 Peak CO₂", f"{stats['max']} kg")
        with col3:
            st.metric("📝 Total Records", stats['count'])
        
        # Animation
        col1, col2 = st.columns([1,3])
        with col1:
            lottie = load_lottie()
            if lottie:
                st_lottie(lottie, height=200)
        
        # Quick action
        with st.expander("⚡ Quick Carbon Check"):
            distance = st.slider("Distance travelled (km)", 0.0, 50.0, 10.0)
            transport = st.selectbox("Transport", ["Car", "Bus", "Bike", "Walk", "Train"])
            if st.button("Calculate Quick CO₂"):
                result = ai_model.calculate(distance, transport, 5.0, "Veg", 1.0)
                st.success(f"*AI Prediction: {result['ai_co2']} kg CO₂*")
    
    elif page == "🧮 Calculator":
        st.header("🧮 *Smart Carbon Calculator*")
        
        with st.form("carbon_calc"):
            col1, col2 = st.columns(2)
            
            with col1:
                st.subheader("🚗 *Travel*")
                distance = st.number_input("Distance (km)", 0.0, 100.0, 10.0)
                transport = st.selectbox("Mode", ["Car", "Bus", "Bike", "Walk", "Train"])
            
            with col2:
                st.subheader("⚡ *Energy*")
                electricity = st.number_input("Electricity (kWh)", 0.0, 50.0, 10.0)
            
            col3, col4 = st.columns(2)
            with col3:
                st.subheader("🍽️ *Food*")
                food = st.selectbox("Type", ["Veg", "Non-Veg", "Vegan"])
            with col4:
                st.subheader("♻️ *Waste*")
                waste = st.slider("Waste (kg)", 0.0, 5.0, 1.0)
            
            col1, col2 = st.columns(2)
            calculate = col1.form_submit_button("🤖 AI Calculate", use_container_width=True)
            save = col2.form_submit_button("💾 Save Record", use_container_width=True)
        
        if calculate:
            with st.spinner("AI calculating your footprint..."):
                result = ai_model.calculate(distance, transport, electricity, food, waste)
            
            # Results
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("📊 Manual", f"{result['manual_co2']} kg")
            with col2:
                st.metric("🤖 AI Predict", f"{result['ai_co2']} kg")
            with col3:
                st.metric("🎯 Confidence", f"{result['confidence']*100}%")
            
            st.subheader("💡 *AI Recommendations*")
            for tip in result['tips']:
                st.info(tip)
        
        if save:
            result = ai_model.calculate(distance, transport, electricity, food, waste)
            success = save_carbon_record(
                st.session_state.user_id, result['ai_co2'], 
                distance, transport, electricity, food, waste
            )
            if success:
                st.success("✅ Record saved!")
                st.balloons()
    
    elif page == "📈 Analytics":
        st.header("📈 *Your Progress Analytics*")
        
        df = get_user_records(st.session_state.user_id)
        if df.empty:
            st.info("👆 Calculate your first record!")
        else:
            # Charts
            col1, col2 = st.columns(2)
            
            with col1:
                fig = px.line(df, x='created_at', y='co2', 
                            title="📉 CO₂ Trend Over Time")
                st.plotly_chart(fig, height=400)
            
            with col2:
                fig_pie = px.pie(df, names='transport', title="Transport Usage")
                st.plotly_chart(fig_pie, height=400)
            
            # Data table
            st.subheader("📋 Recent Records")
            st.dataframe(df[['co2', 'distance', 'transport', 'created_at']].tail(10))

# Footer
st.markdown("---")
st.markdown("*🌿 Made for Hackathon | Team EcoWarriors | Save Earth! ♻️*")
