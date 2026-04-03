# ---------------- IMPORTS ----------------
import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from datetime import datetime
import os

from sklearn.linear_model import LinearRegression

# ---------------- CONFIG ----------------
st.set_page_config(page_title="EcoTrack AI+", page_icon="🌱", layout="wide")

# ---------------- DATA FILE ----------------
FILE = "data.csv"

if not os.path.exists(FILE):
    df = pd.DataFrame(columns=["Distance","Transport","Electricity","Food","CO2"])
    df.to_csv(FILE, index=False)

df = pd.read_csv(FILE)

# ---------------- ENCODING ----------------
transport_map = {"Car":1, "Bike":2, "Bus":3, "Train":4}
food_map = {"Veg":1, "Non-Veg":2}

# ---------------- UI ----------------
st.title("🌱 EcoTrack AI+")
st.subheader("AI Powered Carbon Footprint Tracker")

distance = st.sidebar.slider("Distance",0,100,5)
transport = st.sidebar.selectbox("Transport",list(transport_map.keys()))
electricity = st.sidebar.slider("Electricity",0,20,3)
food = st.sidebar.selectbox("Food",list(food_map.keys()))

# ---------------- BASE CALCULATION ----------------
transport_emission = {"Car":0.21,"Bike":0.1,"Bus":0.05,"Train":0.03}
food_emission = {"Veg":2,"Non-Veg":5}

co2 = distance*transport_emission[transport] + electricity*0.5 + food_emission[food]

# ---------------- SAVE DATA ----------------
if st.sidebar.button("Save"):
    new = pd.DataFrame([{
        "Distance":distance,
        "Transport":transport_map[transport],
        "Electricity":electricity,
        "Food":food_map[food],
        "CO2":co2
    }])
    df = pd.concat([df,new],ignore_index=True)
    df.to_csv(FILE,index=False)
    st.success("Saved!")

# ---------------- ML MODEL ----------------
if len(df) > 5:
    X = df[["Distance","Transport","Electricity","Food"]]
    y = df["CO2"]

    model = LinearRegression()
    model.fit(X,y)

    pred = model.predict([[distance,transport_map[transport],electricity,food_map[food]]])[0]
else:
    pred = co2

# ---------------- OUTPUT ----------------
st.metric("Current CO2",f"{co2:.2f} Kg")
st.metric("Predicted CO2 (ML)",f"{pred:.2f} Kg")

# ---------------- AI SUGGESTIONS ----------------
st.subheader("🤖 Smart AI Suggestions")

if transport == "Car":
    st.info("Switch to Bus or Train → reduce emissions by ~60%")

if electricity > 5:
    st.info("Reduce electricity usage → saves energy & cost")

if food == "Non-Veg":
    st.info("Try Veg meals → lower carbon footprint")

# ---------------- GRAPH ----------------
st.subheader("📊 Data Trend")

if len(df) > 1:
    fig, ax = plt.subplots()
    ax.plot(df["CO2"])
    ax.set_title("CO2 Trend")
    st.pyplot(fig)

# ---------------- ECO SCORE ----------------
score = max(0,100-int(co2*5))
st.progress(score)
st.write(f"Eco Score: {score}/100")
