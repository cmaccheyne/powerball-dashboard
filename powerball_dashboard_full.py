
import streamlit as st
import pandas as pd
import random
import matplotlib.pyplot as plt
import seaborn as sns

st.set_page_config(page_title="Powerball Strategy Dashboard", layout="wide")

# --- Helper Functions ---
def generate_white_numbers(method_label):
    if method_label == "Low Range Cluster":
        pool = list(range(1, 36))
        return sorted(random.sample(pool, 5))
    elif method_label == "High Range Cluster":
        pool = list(range(35, 70))
        return sorted(random.sample(pool, 5))
    elif method_label == "Odd/Even Biased":
        odds = [x for x in range(1, 70) if x % 2 == 1]
        evens = [x for x in range(1, 70) if x % 2 == 0]
        if random.choice([True, False]):
            return sorted(random.sample(odds, 4) + random.sample(evens, 1))
        else:
            return sorted(random.sample(evens, 4) + random.sample(odds, 1))
    elif method_label == "Balanced Spread":
        low = random.sample(range(1, 24), 2)
        mid = random.sample(range(24, 46), 2)
        high = random.sample(range(46, 70), 1)
        return sorted(low + mid + high)

def generate_powerball(red_method_label):
    if red_method_label == "Very Low Range":
        return random.randint(1, 6)
    elif red_method_label == "Low Range":
        return random.randint(7, 13)
    elif red_method_label == "Mid Range":
        return random.randint(14, 20)
    elif red_method_label == "High Range":
        return random.randint(21, 26)

# --- App Layout ---
st.title("Powerball Strategy & Simulation Dashboard")
st.sidebar.header("Simulation Settings")
n_draws = st.sidebar.slider("Number of Draws", 10, 1000, 100)

white_methods = ["Low Range Cluster", "High Range Cluster", "Odd/Even Biased", "Balanced Spread"]
red_methods = ["Very Low Range", "Low Range", "Mid Range", "High Range"]

simulated_data = []
for _ in range(n_draws):
    wm = random.choice(white_methods)
    rm = random.choice(red_methods)
    white = generate_white_numbers(wm)
    red = generate_powerball(rm)
    simulated_data.append({
        "White Numbers": white,
        "Powerball": red,
        "White Method": wm,
        "Red Method": rm
    })

df_sim = pd.DataFrame(simulated_data)
st.subheader("Simulated Powerball Draws")
st.dataframe(df_sim)

st.subheader("Draw Frequency by Method")
col1, col2 = st.columns(2)
with col1:
    wm_counts = df_sim['White Method'].value_counts()
    st.bar_chart(wm_counts)
with col2:
    rm_counts = df_sim['Red Method'].value_counts()
    st.bar_chart(rm_counts)


# --- Strategy Tester ---
st.header("Strategy Tester")
uploaded_file = st.file_uploader("Upload a CSV with your number picks", type=["csv"])
if uploaded_file:
    user_df = pd.read_csv(uploaded_file)
    st.write("Your Uploaded Numbers:")
    st.dataframe(user_df)

    # Example scoring: match counts with simulated draws
    def score_row(user_row):
        white_matches = 0
        powerball_matches = 0
        for _, sim_row in df_sim.iterrows():
            if len(set(user_row[:5]) & set(sim_row['White Numbers'])) >= 3:
                white_matches += 1
            if user_row[5] == sim_row['Powerball']:
                powerball_matches += 1
        return pd.Series({"White Hits": white_matches, "Powerball Hits": powerball_matches})

    scores = user_df.apply(score_row, axis=1)
    st.subheader("Strategy Results (against simulated draws)")
    st.dataframe(pd.concat([user_df, scores], axis=1))

# --- Probability Explorer ---
st.header("Probability Explorer")

col3, col4 = st.columns(2)
with col3:
    st.subheader("White Method Pair Distribution")
    wm_counts = df_sim['White Method'].value_counts().reset_index()
    wm_counts.columns = ['Method', 'Count']
    fig1, ax1 = plt.subplots()
    sns.barplot(data=wm_counts, x="Method", y="Count", ax=ax1)
    ax1.set_title("White Method Distribution")
    st.pyplot(fig1)

with col4:
    st.subheader("Red Method Pair Distribution")
    rm_counts = df_sim['Red Method'].value_counts().reset_index()
    rm_counts.columns = ['Method', 'Count']
    fig2, ax2 = plt.subplots()
    sns.barplot(data=rm_counts, x="Method", y="Count", ax=ax2)
    ax2.set_title("Red Method Distribution")
    st.pyplot(fig2)
