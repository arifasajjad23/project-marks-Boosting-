1# server.py

import json
from datetime import datetime  # <-- ADD THIS LINE
# ... other imports ...
import json
from crypto_utils import (
    generate_challenge, verify_signature, compute_binding_hash,
    generate_rsa_key_pair  # Used here for simplicity, in a real app keys are from client
)

# Placeholder for database
DB_FILE = 'database.json'


def load_db():
    try:
        with open(DB_FILE, 'r') as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return {}


def save_db(db):
    with open(DB_FILE, 'w') as f:
        json.dump(db, f, indent=4)


def register_user(user_id, public_key, device_id):
    """Phase 3 & 5: Registers a new user and device."""
    db = load_db()

    # Check if user exists, if not, create a new entry
    if user_id not in db:
        db[user_id] = {"devices": {}}

    # Phase 5: Compute hash for device binding
    binding_hash = compute_binding_hash(public_key, device_id)

    # Store the public key, device info, and hash
    db[user_id]["devices"][device_id] = {
        "public_key": public_key,
        "hash": binding_hash,
        "registered_at": str(datetime.now())
    }
    save_db(db)
    print(f"Server: User {user_id} registered with device {device_id}. Public Key and Hash stored.")
    return True


def start_login(user_id, device_id):
    """Phase 4: Starts the Challenge-Response process."""
    db = load_db()
    if user_id not in db or device_id not in db[user_id]["devices"]:
        return None, "Error: User or Device not found."

    # Phase 4: Generate and send a random challenge
    challenge = generate_challenge()
    return challenge, None


def complete_login(user_id, device_id, challenge, signature):
    """Phase 4 & 5: Verifies the client's signature."""
    db = load_db()
    device_data = db[user_id]["devices"].get(device_id)

    if not device_data:
        return False, "Error: Device not registered."

    public_key = device_data["public_key"]
    stored_hash = device_data["hash"]

    # Phase 5: Re-check the hash for integrity verification
    recomputed_hash = compute_binding_hash(public_key, device_id)
    if recomputed_hash != stored_hash:
        print("Server: ALERT! Integrity check failed (Hash mismatch).")
        return False, "Authentication Denied: Device data tampered."

    # Phase 4: Verify the signature
    if verify_signature(public_key, challenge, signature):
        print(f"Server: Authentication successful for {user_id} on {device_id}.")
        return True, "Login successful!"
    else:
        print(f"Server: Signature verification failed for {user_id} on {device_id}.")
        return False, "Authentication Failed: Invalid signature."


def revoke_device(user_id, device_id_to_revoke):
    """Phase 6: Revokes a device's public key."""
    db = load_db()
    if user_id in db and device_id_to_revoke in db[user_id]["devices"]:
        del db[user_id]["devices"][device_id_to_revoke]
        save_db(db)
        print(f"Server: Device {device_id_to_revoke} revoked for user {user_id}.")
        return True, "Device revoked."
    return False, "Device not found."


# --- Main Server CLI/API Loop (Phase 1) ---
def main_server_loop():
    print("\n### Passwordless Authentication Server ###")
    while True:
        action = input("Enter option (1: Register, 2: Login, 3: Revoke, exit: 4): ")
        if action == '4':
            break

        user_id = input("Enter User ID: ")
        device_id = input("Enter Device ID: ")

        if action == '1':
            # For server simulation, we generate keys here,
            # but in a real app, the client sends the public key
            private_key, public_key = generate_rsa_key_pair()
            register_user(user_id, public_key, device_id)

        elif action == '2':
            challenge, error = start_login(user_id, device_id)
            if error:
                print(f"Server Response: {error}")
                continue

            # --- Client Simulation (In reality, the client handles this step) ---
            print(f"Server sends Challenge: {challenge[:10]}...")
            # Placeholder: Client would need the private key to sign
            # For this simplified loop, we assume the client successfully signs
            # A real client would communicate the signature back
            # signature = sign_challenge(private_key_from_client, challenge)
            signature = f"SIGNATURE_OF_{challenge[:10]}..._BY_SOME_KEY"  # Simulated signature
            # -------------------------------------------------------------------

            success, message = complete_login(user_id, device_id, challenge, signature)
            print(f"Server Response: {message}")

        elif action == '3':
            revoked, message = revoke_device(user_id, device_id)
            print(f"Server Response: {message}")

        else:
            print("Invalid option.")


if __name__ == "__main__":
    main_server_loop()