import firebase_admin
from firebase_admin import credentials, db
from datetime import datetime


cred = credentials.Certificate("service_key.json")
firebase_admin.initialize_app(cred, {
    "databaseURL": "https://robotics-club-df728-default-rtdb.firebaseio.com/"
})

def log_action(user_id, action, items):
    logs_ref = db.reference("logs")
    logs_ref.push({
        "user_id": user_id,
        "action": action,  # "borrow" or "return"
        "items": items,
        "date": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    })

def borrow_items(user_id, new_items):
    ref = db.reference(f"users/{user_id}")
    user_data = ref.get()

    if not user_data:
        user_data = {
            "user_id": user_id,
            "items": {}
        }

    # add new items to the fetched user_data
    for item, qty in new_items.items():
        user_data["items"][item] = user_data["items"].get(item, 0) + qty

    ref.set(user_data) # send data to firebase
    log_action(user_id, "borrow", new_items)
    print(f"Items borrowed for {user_id}: {new_items}")


def return_items(user_id, returned_items):
    ref = db.reference(f"users/{user_id}")
    user_data = ref.get()

    if not user_data:
        print(f"No record found for user {user_id}")
        return

    # Subtract returned items
    for item, qty in returned_items.items():
        if item in user_data["items"]:
            user_data["items"][item] -= qty
            if user_data["items"][item] <= 0:
                del user_data["items"][item]

    # If no items left, remove user entry
    if not user_data["items"]:
        user_data["items"] = {}
    
    ref.set(user_data)
    log_action(user_id, "return", returned_items)
    print(f"Items returned for {user_id}: {returned_items}")


# Example usage
if __name__ == "__main__":
    # Borrow
    borrow_items("user123", {"led": 19, "resistor": 50})

    # Return some
    # return_items("user123",  {"led": 38, "resistor": 100})
