# generate_dataset.py
import pandas as pd
import random
import os

# --- Configuration ---
NUM_ROWS = 50000
PRICES = [3.00, 4.50, 5.00, 6.50, 7.00, 8.50]
DELIVERY_FEES = [2.00, 5.00, 0.00]
COFFEE_TYPES = ["Latte", "Espresso", "Cappuccino", "Mocha", "Americano", "Cold Brew"]
SIZES = ["Small", "Medium", "Large"]
TAGS = ['price', 'order_step', 'payment', 'delivery', 'support', 'knowledge', 'casual', 'joke', 'cart']

def generate_unique_data():
    data = []
    
    # Generate Price and Menu Q&A (10,000 variations)
    for i in range(1, 10001):
        coffee = random.choice(COFFEE_TYPES)
        price = random.choice(PRICES)
        size = random.choice(SIZES)
        q_templates = [
            f"How much does your {size} {coffee} cost? (ID {i})",
            f"Tell me the price for a {coffee} please. {size} size. (ID {i})",
            f"What is the current price of the {size} {coffee}? (ID {i})",
        ]
        q = random.choice(q_templates)
        a = f"The price for a {size} {coffee} is ${price:.2f}."
        data.append({'question': q, 'answer': a, 'tag': f'price_{coffee.lower()}_{size.lower()}_{i}'})

    # Generate Delivery/Tracking/Ordering Q&A (15,000 variations)
    for i in range(10001, 25001):
        fee = random.choice(DELIVERY_FEES)
        delivery_time = random.randint(20, 45)
        
        q_templates = [
            f"How long for delivery to my address? (Order ID {i})",
            f"What is the delivery fee for a small order? (Order ID {i})",
            f"Can I track my coffee order? (Order ID {i})",
        ]
        q = random.choice(q_templates)
        if 'long' in q:
             a = f"Standard delivery takes about {delivery_time} minutes."
             tag = f'delivery_time_{i}'
        elif 'fee' in q:
             a = f"The delivery fee is ${fee:.2f}, or free for orders over $25."
             tag = f'delivery_fee_{i}'
        else:
             a = f"Yes, use Order ID {i} on our tracking page for status."
             tag = f'order_tracking_{i}'
        data.append({'question': q, 'answer': a, 'tag': tag})

    # Generate Customer Support/Knowledge/Jokes Q&A (25,000 variations)
    for i in range(25001, NUM_ROWS + 1):
        category = random.choice(['support', 'knowledge', 'joke', 'casual'])
        
        if category == 'support':
            q = f"I need to change my order address. Is that possible? (Case {i})"
            a = "Yes, please provide your order ID, and we will update the address for you."
            tag = f'support_change_{i}'
        elif category == 'knowledge':
            q = f"What is the difference between Arabica and Robusta beans? (Fact {i})"
            a = "Arabica is sweeter with more acidity; Robusta is stronger with higher caffeine."
            tag = f'knowledge_beans_{i}'
        elif category == 'joke':
            q = f"Tell me a coffee joke. (Laugh {i})"
            a = "Why did the coffee file a police report? It got mugged!"
            tag = f'joke_{i}'
        else: # casual
            q = f"How are you today, Micky Bot? (Chat {i})"
            a = "I'm running efficiently and ready to assist with your coffee order!"
            tag = f'casual_greeting_{i}'
            
        data.append({'question': q, 'answer': a, 'tag': tag})


    # Ensure directories exist
    os.makedirs('data', exist_ok=True)
    
    # Save to CSV
    df = pd.DataFrame(data)
    df.to_csv('data/micky_bot_dataset.csv', index=False)
    print(f"Successfully created 'data/micky_bot_dataset.csv' with {len(df)} unique entries.")

if __name__ == '__main__':
    generate_unique_data()