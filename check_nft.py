import json
import requests
import time
import os

# --- CONFIGURATION ---
# Replace with your actual NFT ID after you mint it
NFT_ID = "nft1_YOUR_MINTED_NFT_ID_HERE"
METADATA_FILE = "metadata.json"
# ---------------------

def check_and_update():
    # 1. Fetch current on-chain owner from MintGarden API
    url = f"https://api.mintgarden.io/collections/nfts/{NFT_ID}"
    headers = {"accept": "application/json"}
    
    try:
        response = requests.get(url, headers=headers)
        response.raise_for_status()
        nft_data = response.json()
        on_chain_owner = nft_data.get("owner_address")
    except Exception as e:
        print(f"Error fetching NFT data: {e}")
        return

    # 2. Read local metadata.json
    try:
        with open(METADATA_FILE, "r") as f:
            metadata = json.load(f)
    except Exception as e:
        print(f"Error reading metadata.json: {e}")
        return

    # 3. Find the current stored owner
    stored_owner = None
    for attr in metadata.get("attributes", []):
        if attr["trait_type"] == "current_owner":
            stored_owner = attr["value"]
            break

    # 4. Compare and update if a trade happened
    if on_chain_owner and on_chain_owner != stored_owner:
        print(f"Trade detected! Old Owner: {stored_owner} -> New Owner: {on_chain_owner}")
        
        for attr in metadata["attributes"]:
            if attr["trait_type"] == "current_owner":
                attr["value"] = on_chain_owner
            elif attr["trait_type"] == "last_trade_time":
                # Set to current epoch time in milliseconds
                attr["value"] = int(time.time() * 1000)
                
        # Write the updated data back to the file
        with open(METADATA_FILE, "w") as f:
            json.dump(metadata, f, indent=2)
            
        print("metadata.json updated successfully.")
    else:
        print("No trade detected. Owner remains the same.")

if __name__ == "__main__":
    check_and_update()
