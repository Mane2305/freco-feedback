import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import os
from utils.nlp import (
    load_reviews,
    analyze_reviews,
    generate_wordcloud,
    get_sentiment_distribution,
    get_trending_items,
)
from utils.report import generate_summary_report, send_email
import matplotlib.pyplot as plt

# --- PAGE CONFIG ---
st.set_page_config(
    page_title="Freco Café · Smart Feedback",
    page_icon="☕",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- CLEAN DARK THEME (no heavy glass, crisp contrast) ---
st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');
    
    * { font-family: 'Inter', sans-serif; }
    
    .stApp {
        background-color: #0E1117;
        color: #FAFAFA;
    }
    
    /* Remove default Streamlit padding */
    .block-container {
        padding-top: 1.5rem;
        padding-bottom: 1.5rem;
    }
    
    /* Sidebar */
    section[data-testid="stSidebar"] {
        background-color: #1A1C24;
        border-right: 1px solid #2C2F38;
    }
    
    section[data-testid="stSidebar"] .stMarkdown {
        color: #E0E0E0;
    }
    
    /* Cards / containers */
    div[data-testid="stForm"], .stCard {
        background-color: #1E2028;
        border: 1px solid #2F323C;
        border-radius: 16px;
        padding: 1.2rem;
        box-shadow: 0 4px 12px rgba(0,0,0,0.2);
    }
    
    /* Inputs */
    input, textarea, select, div[data-baseweb="select"] > div {
        background-color: #0B0D12 !important;
        border: 1px solid #3A3E4A !important;
        border-radius: 12px !important;
        color: white !important;
        padding: 10px 14px !important;
    }
    
    input:focus, textarea:focus {
        border-color: #FF6B6B !important;
        box-shadow: 0 0 0 2px rgba(255,107,107,0.2) !important;
    }
    
    /* Buttons */
    .stButton > button {
        background: #FF6B6B !important;
        color: white !important;
        font-weight: 600;
        border: none !important;
        border-radius: 40px !important;
        padding: 12px 28px !important;
        transition: all 0.2s;
    }
    
    .stButton > button:hover {
        background: #FF8A8A !important;
        box-shadow: 0 6px 14px rgba(255,107,107,0.3);
        transform: translateY(-2px);
    }
    
    /* Metric cards */
    div[data-testid="stMetric"] {
        background: #1E2028;
        border: 1px solid #2F323C;
        border-radius: 16px;
        padding: 16px;
    }
    
    /* Titles */
    h1, h2, h3 {
        font-weight: 700;
        letter-spacing: -0.02em;
    }
    
    h1 {
        background: linear-gradient(90deg, #FFFFFF, #FFB3B3);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }
    
    /* Divider */
    hr {
        border: none;
        height: 1px;
        background: linear-gradient(90deg, #FF6B6B, #6B5B95, transparent);
        margin: 24px 0;
    }
    
    /* Hide Streamlit branding */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    
    /* Star rating */
    .star-display {
        color: #FFB800;
        font-size: 1.4rem;
        letter-spacing: 4px;
    }
    
    /* Toast */
    .stToast {
        background-color: #1E2028 !important;
        border-left: 6px solid #FF6B6B;
        color: white;
    }
    </style>
""", unsafe_allow_html=True)

# --- DATA DIRECTORY ---
if not os.path.exists("data"):
    os.makedirs("data")

REVIEWS_CSV = "data/reviews.csv"

# --- MENU ITEMS ---
MENU_ITEMS = {
    "Sandwiches": ["Pimentos Pepper Sandwich", "Grilled Cottage Cheese Sandwich",
                   "Chef Special Peri Peri Chicken", "Market Vegetable Sandwich",
                   "Spice Grilled Chicken Sandwich"],
    "Burgers": ["Spinach Fungi Burger", "Pollo Crispy Burger",
                "Mince Chicken Burger", "Verdura Burger"],
    "Pizza": ["Classic Margherita", "Chimichurri Chicken Pizza",
              "Peri Peri Cottage Cheese Pizza", "Pizza Verdura",
              "Cajun Spice Chicken Pizza"],
    "Pasta": ["Spaghetti Aglio e Olio", "Penne Pomodoro",
              "Fungi Fusilli", "Penne White Sauce", "Pesto Fusilli"],
    "Risotto": ["Beetroot Risotto", "Risotto Verdura"],
    "Waffles": ["Triple Chocolate", "Kitkat", "Oreo", "Brownie Waffle",
                "Dark Chocolate", "Milk Chocolate", "Naked Nutella"],
    "Desserts": ["Red Velvet Cheesecake", "Strawberry Cheesecake",
                 "Belgium Chocolate", "American Bites"],
}

# --- SESSION STATE INIT ---
if "selected_categories" not in st.session_state:
    st.session_state.selected_categories = []
if "selected_items" not in st.session_state:
    st.session_state.selected_items = {}  # category -> list of items
if "item_ratings" not in st.session_state:
    st.session_state.item_ratings = {}   # (cat, item) -> rating

# --- HELPER: SAFE CSV APPEND ---
def append_reviews(new_df):
    if not os.path.exists(REVIEWS_CSV):
        new_df.to_csv(REVIEWS_CSV, index=False)
        return

    existing = pd.read_csv(REVIEWS_CSV)
    for col in new_df.columns:
        if col not in existing.columns:
            existing[col] = ""
    for col in existing.columns:
        if col not in new_df.columns:
            new_df[col] = ""
    new_df = new_df[existing.columns]
    pd.concat([existing, new_df], ignore_index=True).to_csv(REVIEWS_CSV, index=False)

# --- CUSTOMER FEEDBACK (dynamic categories & items) ---
def show_customer_form():
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        st.markdown("""
            <div style='text-align: center; margin-bottom: 20px;'>
                <h1 style='font-size: 3rem;'>☕ Freco Café</h1>
                <p style='color: #B0B0B0;'>Your feedback makes us better</p>
                <hr>
            </div>
        """, unsafe_allow_html=True)

    # --- CATEGORY SELECTION (OUTSIDE FORM → dynamic) ---
    st.markdown("#### 🍽️ What did you order?")
    categories = st.multiselect(
        "Select categories",
        list(MENU_ITEMS.keys()),
        default=st.session_state.selected_categories,
        key="cat_selector",
        help="Pick one or more categories"
    )

    # Update session state when categories change
    if categories != st.session_state.selected_categories:
        st.session_state.selected_categories = categories
        # Remove items from unselected categories
        for cat in list(st.session_state.selected_items.keys()):
            if cat not in categories:
                del st.session_state.selected_items[cat]
        # Remove ratings for removed items
        for key in list(st.session_state.item_ratings.keys()):
            if key[0] not in categories:
                del st.session_state.item_ratings[key]
        st.rerun()

    # --- ITEM SELECTION (dynamic) ---
    if st.session_state.selected_categories:
        for cat in st.session_state.selected_categories:
            st.markdown(f"**{cat}**")
            # Get current items for this category
            current_items = st.session_state.selected_items.get(cat, [])
            items = st.multiselect(
                f"Items from {cat}",
                MENU_ITEMS[cat],
                default=current_items,
                key=f"items_{cat}",
                label_visibility="collapsed"
            )
            # Update session state
            if items != current_items:
                st.session_state.selected_items[cat] = items
                # Remove ratings for deselected items
                for key in list(st.session_state.item_ratings.keys()):
                    if key[0] == cat and key[1] not in items:
                        del st.session_state.item_ratings[key]
                st.rerun()

    # --- RATINGS (displayed instantly) ---
    rating_containers = []
    for cat, items in st.session_state.selected_items.items():
        for item in items:
            cols = st.columns([2, 1, 1])
            with cols[0]:
                st.write(f"**{item}**")
            with cols[1]:
                rating_key = (cat, item)
                current_rating = st.session_state.item_ratings.get(rating_key, 4)
                rating = st.select_slider(
                    f"Rate {item}",
                    options=[1, 2, 3, 4, 5],
                    value=current_rating,
                    key=f"rating_{cat}_{item}",
                    label_visibility="collapsed"
                )
                st.session_state.item_ratings[rating_key] = rating
            with cols[2]:
                stars = "★" * rating + "☆" * (5 - rating)
                st.markdown(f"<span class='star-display'>{stars}</span>", unsafe_allow_html=True)

    # --- FEEDBACK FORM (inside form, for submission only) ---
    with st.form("feedback_form", clear_on_submit=True):
        st.markdown("#### 👤 Your details")
        col_a, col_b = st.columns(2)
        with col_a:
            customer_name = st.text_input("Name (optional)", placeholder="Alex", label_visibility="collapsed")
        with col_b:
            customer_email = st.text_input("Email (optional)", placeholder="hello@domain.com", label_visibility="collapsed")
        customer_phone = st.text_input("📞 Phone (optional)", placeholder="+1 234 567 8900", label_visibility="collapsed")

        st.markdown("#### 💬 Your experience")
        review = st.text_area(
            "Comments",
            placeholder="What did you love? What could be better?",
            height=100,
            label_visibility="collapsed"
        )

        col_x, col_y = st.columns(2)
        with col_x:
            visit_type = st.selectbox("Visit type", ["Dine-in", "Takeaway", "Delivery"])
        with col_y:
            would_recommend = st.selectbox("Recommend us?", ["Yes", "Maybe", "No"])

        submitted = st.form_submit_button("✨ Submit feedback", use_container_width=True)

        if submitted:
            # Build list of selected items with ratings
            selected_items_with_ratings = []
            for cat, items in st.session_state.selected_items.items():
                for item in items:
                    rating = st.session_state.item_ratings.get((cat, item), 4)
                    selected_items_with_ratings.append({
                        "category": cat,
                        "item": item,
                        "rating": rating
                    })

            if not selected_items_with_ratings:
                st.toast("⚠️ Please select at least one item.", icon="⚠️")
            else:
                timestamp = datetime.now()
                data = []
                for entry in selected_items_with_ratings:
                    data.append({
                        "timestamp": timestamp,
                        "customer_name": customer_name.strip() if customer_name else "Anonymous",
                        "customer_email": customer_email.strip() if customer_email else "",
                        "customer_phone": customer_phone.strip() if customer_phone else "",
                        "category": entry["category"],
                        "item": entry["item"],
                        "rating": entry["rating"],
                        "review": review.strip(),
                        "visit_type": visit_type,
                        "would_recommend": would_recommend
                    })

                df_new = pd.DataFrame(data)
                append_reviews(df_new)

                # Clear selections after successful submit
                st.session_state.selected_categories = []
                st.session_state.selected_items = {}
                st.session_state.item_ratings = {}
                st.toast("✅ Thank you! Your feedback makes us better.", icon="🎉")
                st.balloons()
                st.rerun()

# --- ADMIN DASHBOARD (unchanged, works perfectly) ---
def show_admin_dashboard():
    st.markdown("<h1 style='font-size: 2.5rem;'>📊 Freco Analytics</h1>", unsafe_allow_html=True)

    df_reviews = load_reviews()
    if df_reviews.empty:
        st.info("📭 No reviews yet. Generating sample data...")
        create_sample_data()
        df_reviews = load_reviews()

    df_reviews['timestamp'] = pd.to_datetime(df_reviews['timestamp'])

    # Sidebar filters
    with st.sidebar:
        st.markdown("### 🔍 Filters")
        min_date = df_reviews['timestamp'].min().date()
        max_date = df_reviews['timestamp'].max().date()
        date_range = st.date_input("Date range", value=(min_date, max_date), min_value=min_date, max_value=max_date)
        start_date, end_date = date_range if isinstance(date_range, tuple) and len(date_range) == 2 else (date_range, date_range)
        all_cats = ["All"] + list(df_reviews['category'].unique())
        selected_category = st.selectbox("Category", all_cats)
        rating_filter = st.slider("Minimum rating", 1, 5, 1)

    # Apply filters
    mask = (df_reviews['timestamp'].dt.date >= start_date) & (df_reviews['timestamp'].dt.date <= end_date) # type: ignore
    filtered_df = df_reviews.loc[mask]
    if selected_category != "All":
        filtered_df = filtered_df[filtered_df['category'] == selected_category]
    filtered_df = filtered_df[filtered_df['rating'] >= rating_filter]

    if filtered_df.empty:
        st.warning("No reviews match the selected filters.")
        return

    avg_rating_cat, analyzed_df, weekly_rating, _ = analyze_reviews(filtered_df)

    # Metrics
    st.markdown("### 📌 Key metrics")
    col1, col2, col3, col4 = st.columns(4)
    total = len(analyzed_df)
    avg_rating = analyzed_df['rating'].mean()
    avg_sent = analyzed_df['sentiment_score'].mean() if 'sentiment_score' in analyzed_df.columns else 0
    recommend_rate = (analyzed_df['would_recommend'] == 'Yes').sum() / total * 100 if 'would_recommend' in analyzed_df.columns else 0
    col1.metric("Total reviews", f"{total}")
    col2.metric("Avg rating", f"{avg_rating:.2f}/5")
    sentiment_label = "Positive 😊" if avg_sent > 0.1 else "Neutral 😐" if avg_sent > -0.1 else "Negative 😟"
    col3.metric("Sentiment", sentiment_label)
    col4.metric("Would recommend", f"{recommend_rate:.0f}%")

    # Tabs
    tab1, tab2, tab3, tab4 = st.tabs(["📈 Overview", "🎯 Deep dive", "💬 Reviews", "📧 Reports"])

    with tab1:
        colL, colR = st.columns(2)
        with colL:
            st.markdown("**⭐ Rating distribution**")
            rating_counts = analyzed_df['rating'].value_counts().sort_index()
            fig = px.bar(x=rating_counts.index, y=rating_counts.values, labels={'x': 'Rating', 'y': 'Count'},
                         color=rating_counts.values, color_continuous_scale='reds')
            fig.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)', font=dict(color='white'))
            st.plotly_chart(fig, use_container_width=True)
        with colR:
            st.markdown("**🏆 Top categories**")
            fig = px.bar(x=avg_rating_cat.values, y=avg_rating_cat.index, orientation='h',
                         labels={'x': 'Avg rating', 'y': ''}, color=avg_rating_cat.values,
                         color_continuous_scale='rdylgn')
            fig.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)', font=dict(color='white'))
            st.plotly_chart(fig, use_container_width=True)
        st.markdown("**📅 Rating trend**")
        fig = go.Figure(go.Scatter(x=weekly_rating.index, y=weekly_rating.values, mode='lines+markers',
                                   line=dict(color='#FF6B6B', width=3)))
        fig.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)', font=dict(color='white'))
        st.plotly_chart(fig, use_container_width=True)

    with tab2:
        colL, colR = st.columns(2)
        with colL:
            st.markdown("**😊 Sentiment breakdown**")
            sent_dist = get_sentiment_distribution(analyzed_df)
            fig = px.pie(values=list(sent_dist.values()), names=list(sent_dist.keys()),
                         color_discrete_sequence=['#FF6B6B', '#FFD93D', '#6BCF7F'])
            fig.update_layout(paper_bgcolor='rgba(0,0,0,0)', font=dict(color='white'))
            st.plotly_chart(fig, use_container_width=True)
        with colR:
            st.markdown("**🔥 Trending items**")
            trending = get_trending_items(analyzed_df)
            for i, (item, score) in enumerate(trending[:5], 1):
                st.markdown(f"""
                <div style='background: #252832; border-radius: 10px; padding: 12px; margin: 6px 0; border-left: 5px solid #FF6B6B;'>
                    <strong style='color:white;'>#{i} {item}</strong><br>
                    <span style='color:#B0B0B0;'>score: {score:.2f}</span>
                </div>
                """, unsafe_allow_html=True)
        st.markdown("**☁️ Customer voice**")
        all_reviews = " ".join(analyzed_df["review"].dropna().astype(str))
        if all_reviews.strip():
            wc = generate_wordcloud(all_reviews)
            if wc:
                fig, ax = plt.subplots(figsize=(10, 5))
                ax.imshow(wc, interpolation='bilinear')
                ax.axis('off')
                fig.patch.set_alpha(0)
                st.pyplot(fig)

    with tab3:
        st.markdown("**💬 Recent feedback**")
        display_df = analyzed_df.sort_values('timestamp', ascending=False).head(15)
        for _, row in display_df.iterrows():
            sentiment_color = "#6bcf7f" if row['sentiment_score'] > 0.1 else "#ffd93d" if row['sentiment_score'] > -0.1 else "#ff6b6b"
            stars = "★" * int(row['rating']) + "☆" * (5 - int(row['rating']))
            st.markdown(f"""
            <div style='background: #1E2028; border-radius: 14px; padding: 18px; margin: 12px 0; border: 1px solid #2F323C;'>
                <div style='display:flex; justify-content:space-between;'>
                    <div><span style='font-weight:700;'>{row.get('customer_name','Anonymous')}</span>
                    <span style='color:{sentiment_color}; margin-left:8px;'>●</span>
                    <span style='color:#888; font-size:0.85rem; margin-left:8px;'>{row['timestamp'].strftime('%d %b %Y, %H:%M')}</span></div>
                    <div style='color:#FFB800;'>{stars}</div>
                </div>
                <div style='margin:10px 0; color:#B0B0B0;'>{row['category']} · {row['item']}</div>
                <p style='color:#DDD; font-style:italic;'>“{row['review'] if row['review'] else 'No written review'}”</p>
            </div>
            """, unsafe_allow_html=True)

    with tab4:
        st.markdown("**📧 Executive summary**")
        report = generate_summary_report(analyzed_df)
        with st.expander("📄 View full report", expanded=True):
            st.markdown(report)
        admin_email = st.text_input("Send to email", placeholder="admin@frecocafe.com")
        if st.button("📨 Send report", use_container_width=True):
            if admin_email:
                success = send_email("Freco Café Weekly Report", report, admin_email)
                st.toast("Report delivered" if success else "SMTP not configured", icon="📬")
            else:
                st.toast("Please enter an email address", icon="⚠️")

# --- SAMPLE DATA (updated) ---
def create_sample_data():
    import random
    sample_reviews = [
        "Absolutely loved the pizza! The crust was perfect and the toppings were fresh.",
        "Great ambiance and friendly staff. The pasta was delicious!",
        "The burger was okay, but the fries were a bit soggy.",
        "Amazing desserts! Will definitely come back for the cheesecake.",
        "Quick service and tasty food. Highly recommend the sandwiches.",
        "The coffee was excellent. Perfect place for a morning breakfast.",
        "Food was good but the wait time was too long.",
        "Best waffles in town! Loved every bite.",
        "The risotto was creamy and flavorful. Five stars!",
        "Decent food but the portion sizes could be bigger."
    ]
    categories = list(MENU_ITEMS.keys())
    data = []
    for i in range(50):
        cat = random.choice(categories)
        item = random.choice(MENU_ITEMS[cat])
        rating = random.choices([3,4,5], weights=[1,3,6])[0]
        ts = datetime.now() - timedelta(days=random.randint(0, 30), hours=random.randint(0,23))
        data.append({
            "timestamp": ts,
            "customer_name": f"Guest_{i+1}",
            "customer_email": f"guest{i+1}@example.com",
            "customer_phone": f"+1 555-{random.randint(100,999)}-{random.randint(1000,9999)}",
            "category": cat,
            "item": item,
            "rating": rating,
            "review": random.choice(sample_reviews),
            "visit_type": random.choice(["Dine-in", "Takeaway", "Delivery"]),
            "would_recommend": random.choice(["Yes", "Yes", "Maybe", "No"])
        })
    pd.DataFrame(data).to_csv(REVIEWS_CSV, index=False)

# --- MAIN ---
def main():
    with st.sidebar:
        st.markdown("""
        <div style='text-align:center; margin: 25px 0;'>
            <span style='font-size: 3.5rem;'>☕</span>
            <h2 style='color:white; margin-top:0;'>Freco</h2>
            <p style='color:#B0B0B0;'>smart feedback</p>
        </div>
        """, unsafe_allow_html=True)
        st.markdown("---")
        mode = st.radio("Mode", ["🙋 Customer feedback", "📊 Admin dashboard"], label_visibility="collapsed")
        if mode == "📊 Admin dashboard":
            st.markdown("---")
            pwd = st.text_input("Admin password", type="password", placeholder="••••••••")
            if pwd != "admin123" and pwd != "":
                st.error("Access denied")
        st.markdown("---")
        st.markdown("<div style='text-align:center; color:#666; font-size:0.8rem;'>v2.1 · clean dark</div>", unsafe_allow_html=True)

    if mode == "🙋 Customer feedback":
        show_customer_form()
    else:
        if 'pwd' in locals() and pwd == "admin123": # type: ignore
            show_admin_dashboard()
        else:
            st.info("🔐 Enter admin password in the sidebar.")
            show_customer_form()

if __name__ == "__main__":
    main()