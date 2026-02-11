"""
Sample Data Generator for Freco Café
Generates realistic customer feedback data for testing and demonstration
"""

import pandas as pd
import random
from datetime import datetime, timedelta

# Menu items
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

# Sample reviews - Positive
POSITIVE_REVIEWS = [
    "Absolutely loved it! The quality was outstanding and the presentation was beautiful.",
    "Best meal I've had in a long time. Will definitely be coming back!",
    "The flavors were incredible. You can tell the chef really knows what they're doing.",
    "Outstanding service and delicious food. Highly recommend!",
    "Perfect! Everything from the ambiance to the food was top-notch.",
    "Exceeded my expectations. The ingredients were fresh and the taste was amazing.",
    "Wonderful experience! The staff was friendly and the food came quickly.",
    "Absolutely delicious! Worth every penny. Five stars!",
    "This place is a hidden gem. The food is consistently excellent.",
    "Fantastic! The portion sizes were generous and everything tasted great.",
]

# Sample reviews - Neutral
NEUTRAL_REVIEWS = [
    "It was okay. Nothing special but not bad either.",
    "Decent food, reasonable prices. Would come back if nearby.",
    "Average experience. Food was good but could be better.",
    "Not bad, but I've had better. Service was fine.",
    "It's alright. The food is okay for the price.",
    "Standard fare. Nothing to complain about, nothing to rave about.",
    "Acceptable quality. Met my expectations.",
    "Good enough. The food was as expected.",
    "Satisfactory. Would consider returning.",
    "Fair quality. The food was fresh but lacked wow factor.",
]

# Sample reviews - Negative
NEGATIVE_REVIEWS = [
    "Disappointed with the quality. Expected much better.",
    "Not worth the price. The portion was small and taste was average.",
    "Service was slow and the food was lukewarm when it arrived.",
    "The quality has gone downhill. Not as good as it used to be.",
    "Overpriced for what you get. Won't be returning.",
    "The food was bland and lacked flavor. Very disappointing.",
    "Had to wait too long and the food wasn't even that good.",
    "Not impressed. Many better options available nearby.",
    "The ingredients didn't taste fresh. Quality needs improvement.",
    "Below average. The presentation was nice but taste was lacking.",
]

# Customer names
CUSTOMER_NAMES = [
    "Sarah Johnson", "Michael Chen", "Emma Williams", "James Rodriguez",
    "Olivia Brown", "William Davis", "Sophia Martinez", "Benjamin Wilson",
    "Ava Anderson", "Lucas Taylor", "Isabella Thomas", "Mason Jackson",
    "Mia White", "Ethan Harris", "Charlotte Martin", "Alexander Lee",
    "Amelia Thompson", "Daniel Garcia", "Harper Robinson", "Matthew Clark",
]

def generate_sample_data(num_reviews=100, days_back=30):
    """
    Generate sample feedback data
    
    Parameters:
    -----------
    num_reviews : int
        Number of reviews to generate
    days_back : int
        Number of days to spread reviews across
    """
    
    data = []
    
    for i in range(num_reviews):
        # Random category and item
        category = random.choice(list(MENU_ITEMS.keys()))
        item = random.choice(MENU_ITEMS[category])
        
        # Rating with bias towards positive (more realistic)
        rating = random.choices([1, 2, 3, 4, 5], weights=[5, 10, 15, 35, 35])[0]
        
        # Review based on rating
        if rating >= 4:
            review = random.choice(POSITIVE_REVIEWS)
        elif rating == 3:
            review = random.choice(NEUTRAL_REVIEWS)
        else:
            review = random.choice(NEGATIVE_REVIEWS)
        
        # Random timestamp within last N days
        days_ago = random.randint(0, days_back)
        hours_ago = random.randint(0, 23)
        minutes_ago = random.randint(0, 59)
        timestamp = datetime.now() - timedelta(
            days=days_ago, 
            hours=hours_ago, 
            minutes=minutes_ago
        )
        
        # Customer info
        customer_name = random.choice(CUSTOMER_NAMES)
        customer_email = f"{customer_name.lower().replace(' ', '.')}@email.com"
        
        # Visit type
        visit_type = random.choices(
            ["Dine-in", "Takeaway", "Delivery"],
            weights=[50, 30, 20]
        )[0]
        
        # Recommendation
        if rating >= 4:
            would_recommend = random.choices(["Yes", "Maybe", "No"], weights=[80, 15, 5])[0]
        elif rating == 3:
            would_recommend = random.choices(["Yes", "Maybe", "No"], weights=[30, 50, 20])[0]
        else:
            would_recommend = random.choices(["Yes", "Maybe", "No"], weights=[10, 30, 60])[0]
        
        data.append({
            "timestamp": timestamp,
            "customer_name": customer_name,
            "customer_email": customer_email,
            "category": category,
            "item": item,
            "rating": rating,
            "review": review,
            "visit_type": visit_type,
            "would_recommend": would_recommend
        })
    
    # Create DataFrame
    df = pd.DataFrame(data)
    
    # Sort by timestamp
    df = df.sort_values('timestamp', ascending=False)
    
    return df

def save_sample_data(filename="data/reviews.csv", num_reviews=100, days_back=30):
    """
    Generate and save sample data to CSV
    """
    import os
    
    # Create data directory if it doesn't exist
    os.makedirs("data", exist_ok=True)
    
    # Generate data
    df = generate_sample_data(num_reviews, days_back)
    
    # Save to CSV
    df.to_csv(filename, index=False)
    
    print(f"✅ Generated {num_reviews} sample reviews")
    print(f"📁 Saved to: {filename}")
    print(f"\n📊 Statistics:")
    print(f"   - Average Rating: {df['rating'].mean():.2f}/5.0")
    print(f"   - Date Range: {df['timestamp'].min().date()} to {df['timestamp'].max().date()}")
    print(f"   - Categories: {df['category'].nunique()}")
    print(f"   - Unique Items: {df['item'].nunique()}")
    print(f"\n📈 Rating Distribution:")
    print(df['rating'].value_counts().sort_index())
    
    return df

if __name__ == "__main__":
    # Generate 100 reviews spanning last 30 days
    save_sample_data(num_reviews=100, days_back=30)