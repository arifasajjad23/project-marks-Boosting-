# client.py

import os
from crypto_utils import generate_aes_key, aes_encrypt, aes_decrypt

# Placeholder for client-side storage file
CLIENT_STORAGE_FILE = 'local_keys/encrypted_secret.txt'
# Placeholder for the user's local PIN/factor used to unlock the AES key
SIMULATED_USER_PIN = "1234"


def derive_key_from_pin(pin):
    """Simulates deriving the AES key from a local factor like a PIN."""
    # In a real app, this would use KDF (Key Derivation Function) like PBKDF2
    # For this simulation, we'll use a constant for simplicity
    print("LOG: Deriving local AES key from simulated PIN...")
    return generate_aes_key()  # Reusing the generator from crypto_utils


def secure_local_storage_setup():
    """
    Phase 2 implementation:
    1. Generate a placeholder secret (to be replaced by the private key later).
    2. Encrypt it using AES.
    3. Store the encrypted secret.
    """
    print("\n--- Phase 2: Secure Local Storage Setup ---")

    # 1. Generate a placeholder secret (what we want to protect)
    placeholder_secret = "This is a placeholder for the RSA Private Key!"[cite: 74]

    # Get the local AES key (derived from a PIN/Biometric hash) [cite: 28, 30]
    local_unlock_key = derive_key_from_pin(SIMULATED_USER_PIN)

    # 2. Encrypt the secret using the local key
    encrypted_data = aes_encrypt(placeholder_secret, local_unlock_key)

    # Ensure the storage directory exists (matches your file structure)
    os.makedirs(os.path.dirname(CLIENT_STORAGE_FILE), exist_ok=True)

    # 3. Store the encrypted secret to a local file
    with open(CLIENT_STORAGE_FILE, 'w') as f:
        # We store only the encrypted data, not the unlock key (in a real system)
        f.write(encrypted_data)

    print(f"CLIENT: Placeholder secret is encrypted and stored at {CLIENT_STORAGE_FILE}.")
    print("CLIENT: The local AES key will be regenerated/re-derived upon login.")
    return local_unlock_key


def retrieve_and_decrypt_secret(local_unlock_key):
    """
    Decrypts the secret from the file and uses it in memory.
    """
    print("\n--- Retrieving Secret for Use ---")
    try:
        # 1. Retrieve the encrypted secret from storage
        with open(CLIENT_STORAGE_FILE, 'r') as f:
            encrypted_data = f.read()

        # 2. Decrypt it in memory [cite: 75]
        decrypted_secret = aes_decrypt(encrypted_data, local_unlock_key)

        print(f"CLIENT: Secret successfully decrypted in memory: {decrypted_secret[:40]}...")

        # 3. Wipe the key/secret from memory after use [cite: 33] (Simulated)
        decrypted_secret = None
        print("CLIENT: Decrypted secret wiped from memory.")

    except FileNotFoundError:
        print(f"CLIENT: Error: Encrypted data file not found at {CLIENT_STORAGE_FILE}")

    # We return the local_unlock_key for the next phase (Phase 3)
    return local_unlock_key


if __name__ == "__main__":
    # 1. Run setup: Encrypt and save the placeholder secret
    local_key = secure_local_storage_setup()

    # 2. Run retrieval: Load the encrypted secret, decrypt it, and wipe it
    retrieve_and_decrypt_secret(local_key)