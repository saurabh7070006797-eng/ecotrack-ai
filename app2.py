import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
from datetime import datetime
import os

# ---------------- CONFIG ----------------
st.set_page_config(page_title="EcoTrack AI", page_icon="🌱")

st.title("🌱 EcoTrack AI")
st.markdown("### Smart Carbon Footprint Tracker")

# ---------------- SIDEBAR ----------------
st.sidebar.header("Enter Your Details")

distance = st.sidebar.number_input("🚗 Distance (km)", min_value=0.0, value=5.0)

transport = st.sidebar.selectbox(
    "Transport",
    ["Car", "Bike", "Bus", "Train"]
)

electricity = st.sidebar.number_input("⚡ Electricity Units", min_value=0.0, value=3.0)

food = st.sidebar.selectbox("🍽️ Food Type", ["Veg", "Non-Veg"])

# ---------------- CONSTANTS ----------------
factors = {
    "Car": 0.2,
    "Bike": 0.1,
    "Bus": 0.05,
    "Train": 0.04
}

ELECTRICITY_CO2 = 0.82

# ---------------- CALCULATIONS ----------------
transport_co2 = distance * factors[transport]
electricity_co2 = electricity * ELECTRICITY_CO2
food_co2 = 2 if food == "Veg" else 5

total = transport_co2 + electricity_co2 + food_co2

# ---------------- RESULT ----------------
st.subheader("📊 Your Carbon Footprint")
st.metric("Total CO₂ (kg/day)", f"{total:.2f}")

# ---------------- ECO SCORE ----------------
if total <= 5:
    score = 95
    status = "🌟 Excellent"
elif total <= 10:
    score = 75
    status = "👍 Moderate"
else:
    score = 40
    status = "⚠️ High"

st.subheader(f"Eco Score: {score}/100 {status}")
st.progress(score)

# ---------------- SUGGESTIONS ----------------
st.write("### 🤖 Suggestions")

if total > 10:
    st.warning("Reduce emissions! Use public transport & save electricity.")
else:
    st.success("Great job! You're eco-friendly!")

if food == "Non-Veg":
    st.write("🍀 Try plant-based meals 2–3 times a week")

if electricity > 5:
    st.write("💡 Turn off unused appliances")

# ---------------- PIE CHART ----------------
st.write("### 📊 Emission Breakdown")

labels = ['Transport', 'Electricity', 'Food']
values = [transport_co2, electricity_co2, food_co2]

fig, ax = plt.subplots()
ax.pie(values, labels=labels, autopct='%1.1f%%')
ax.axis('equal')
st.pyplot(fig)

# ---------------- SAVE DATA ----------------
data = {
    "Date": datetime.now().strftime("%Y-%m-%d %H:%M"),
    "Transport": transport,
    "Distance": distance,
    "Electricity": electricity,
    "Food": food,
    "CO2": total
}

df = pd.DataFrame([data])

file = "data.csv"

if os.path.exists(file):
    df.to_csv(file, mode='a', header=False, index=False)
else:
    df.to_csv(file, index=False)

# ---------------- HISTORY ----------------
st.write("### 📈 Emission History")

if os.path.exists(file):
    history = pd.read_csv(file)

    st.dataframe(history.tail(5))

    # Line chart
    fig2, ax2 = plt.subplots()
    ax2.plot(history["CO2"])
    ax2.set_title("CO₂ Trend")
    ax2.set_xlabel("Entries")
    ax2.set_ylabel("CO₂ (kg)")
    st.pyplot(fig2)
# ---------------- ADVANCED ANALYTICS ----------------
st.write("### 📊 Advanced Analytics")

if os.path.exists(file):
    history = pd.read_csv(file)

    # Convert date column
    history["Date"] = pd.to_datetime(history["Date"])

    # ---------------- LINE GRAPH ----------------
    st.write("#### 📈 CO₂ Trend Over Time")
    fig3, ax3 = plt.subplots()
    ax3.plot(history["Date"], history["CO2"], marker='o')
    ax3.set_xlabel("Date")
    ax3.set_ylabel("CO₂ (kg)")
    ax3.set_title("Carbon Emission Trend")
    plt.xticks(rotation=45)
    st.pyplot(fig3)

    # ---------------- BAR CHART ----------------
    st.write("#### 📊 Last 7 Entries Comparison")
    last7 = history.tail(7)

    fig4, ax4 = plt.subplots()
    ax4.bar(last7["Date"].astype(str), last7["CO2"])
    ax4.set_xlabel("Date")
    ax4.set_ylabel("CO₂")
    ax4.set_title("Last 7 Days Emissions")
    plt.xticks(rotation=45)
    st.pyplot(fig4)

    # ---------------- WEEKLY VS MONTHLY ----------------
    st.write("#### 🌍 Weekly vs Monthly Comparison")

    weekly_avg = history["CO2"].tail(7).mean()
    monthly_avg = history["CO2"].tail(30).mean()

    fig5, ax5 = plt.subplots()
    ax5.bar(["Weekly Avg", "Monthly Avg"], [weekly_avg, monthly_avg])
    ax5.set_title("Weekly vs Monthly CO₂")
    st.pyplot(fig5)

    # ---------------- TRANSPORT ANALYSIS ----------------
    st.write("#### 🚗 Transport Usage Impact")

    transport_group = history.groupby("Transport")["CO2"].mean()

    fig6, ax6 = plt.subplots()
    ax6.bar(transport_group.index, transport_group.values)
    ax6.set_title("Avg CO₂ by Transport")
    ax6.set_xlabel("Transport")
    ax6.set_ylabel("CO₂")
    st.pyplot(fig6)

    # ---------------- INSIGHTS ----------------
    st.write("### 🧠 Insights")

    avg_co2 = history["CO2"].mean()
    max_co2 = history["CO2"].max()

    st.info(f"📊 Average CO₂: {avg_co2:.2f} kg")
    st.warning(f"⚠️ Highest CO₂ recorded: {max_co2:.2f} kg")

    # ---------------- GOAL TRACKING ----------------
    st.write("### 🎯 Set Your Goal")

    goal = st.number_input("Enter your daily CO₂ goal (kg)", min_value=1.0, value=5.0)

    if total <= goal:
        st.success("🎉 You achieved your goal today!")
    else:
        st.error("⚠️ You exceeded your goal. Try reducing emissions.")


