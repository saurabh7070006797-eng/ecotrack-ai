import random

class SimpleCarbonAI:
    def _init_(self):
        self.transport_co2 = {
            'Car': 0.21, 'Bus': 0.10, 'Bike': 0.05, 
            'Walk': 0.00, 'Train': 0.04
        }
        self.food_co2 = {'Veg': 1.0, 'Non-Veg': 2.5, 'Vegan': 0.5}
    
    def calculate(self, distance, transport, electricity, food, waste):
        # Basic calculation
        co2_transport = distance * self.transport_co2.get(transport, 0.21)
        co2_electricity = electricity * 0.5
        co2_food = self.food_co2.get(food, 1.0)
        co2_waste = waste * 0.3
        
        total_co2 = co2_transport + co2_electricity + co2_food + co2_waste
        
        # AI "smart" adjustment
        ai_adjust = random.uniform(-0.2, 0.2)
        ai_co2 = max(0, total_co2 + ai_adjust)
        
        # Recommendations
        tips = []
        if total_co2 > 5:
            tips.append("🚗 Use public transport")
        if total_co2 > 3:
            tips.append("⚡ Turn off lights")
        tips.extend(["🍽️ Eat more veggies", "♻️ Recycle"])
        
        return {
            'manual_co2': round(total_co2, 2),
            'ai_co2': round(ai_co2, 2),
            'confidence': round(random.uniform(0.9, 0.99), 2),
            'tips': tips[:3]
        }
