from app import app, db
from models import MenuItem

def add_new_items():
    # Define new items based on images found in static/images/
    # Image filenames: Aalu Stick.jpg, Biryani.jpg, French Fries.jpg, Fried Rice.jpg, 
    # Grilled Chicken.jpg, Pakoda.jpg, Sandwich.jpg, Sausage.jpg, kothey momo.jpg
    
    new_items = [
        {
            "name": "Aalu Stick",
            "description": "Crispy potato sticks seasoned with special spices.",
            "price": 5.99,
            "category": "Starters",
            "image_url": "/static/images/Aalu Stick.jpg"
        },
        {
            "name": "Biryani",
            "description": "Aromatic basmati rice cooked with herbs and spices.",
            "price": 12.99,
            "category": "Main",
            "image_url": "/static/images/Biryani.jpg"
        },
        {
            "name": "French Fries",
            "description": "Classic golden crispy fries.",
            "price": 4.99,
            "category": "Starters",
            "image_url": "/static/images/French Fries.jpg"
        },
        {
            "name": "Fried Rice",
            "description": "Wok-tossed rice with fresh vegetables and soy sauce.",
            "price": 10.99,
            "category": "Main",
            "image_url": "/static/images/Fried Rice.jpg"
        },
        {
            "name": "Grilled Chicken",
            "description": "Juicy grilled chicken breast with roasted veggies.",
            "price": 13.99,
            "category": "Main",
            "image_url": "/static/images/Grilled Chicken.jpg"
        },
        {
            "name": "Veg Pakoda",
            "description": "Crispy fried vegetable fritters.",
            "price": 5.50,
            "category": "Starters",
            "image_url": "/static/images/Pakoda.jpg"
        },
        {
            "name": "Club Sandwich",
            "description": "Fresh toasted sandwich with layers of fillings.",
            "price": 7.99,
            "category": "Main",
            "image_url": "/static/images/Sandwich.jpg"
        },
        {
            "name": "Grilled Sausage",
            "description": "Premium sausages grilled to perfection.",
            "price": 6.99,
            "category": "Starters",
            "image_url": "/static/images/Sausage.jpg"
        },
        {
            "name": "Kothey Momo",
            "description": "Pan-fried Himalayan dumplings with spicy dipping sauce.",
            "price": 9.99,
            "category": "Starters",
            "image_url": "/static/images/kothey momo.jpg"
        }
    ]

    print("Checking for new items to add...")
    added_count = 0
    
    with app.app_context():
        for item_data in new_items:
            # Check if item already exists to avoid duplicates
            existing = MenuItem.query.filter_by(name=item_data["name"]).first()
            if not existing:
                new_item = MenuItem(
                    name=item_data["name"],
                    description=item_data["description"],
                    price=item_data["price"],
                    category=item_data["category"],
                    image_url=item_data["image_url"]
                )
                db.session.add(new_item)
                print(f"Adding: {item_data['name']}")
                added_count += 1
            else:
                print(f"Skipping: {item_data['name']} (already exists)")
        
        db.session.commit()
        print(f"\nSuccess! Added {added_count} new items to the menu.")

if __name__ == "__main__":
    add_new_items()
