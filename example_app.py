from pqmpc.api import PQMPCContext

def main():
    # 1. Setup the secure environment
    # This initializes the Committees and runs Distributed KeyGen
    mpc = PQMPCContext(num_parties=10)

    print("\n--- Use Case: Secure Summation (Voting) ---")
    
    # 2. Inputs (Secret Data)
    votes = [1, 0, 1, 1, 0] # 1 = Yes, 0 = No
    enc_votes = []

    print(f"Encrypting {len(votes)} votes...")
    for v in votes:
        # Encrypts input locally using the distributed Public Key
        enc_v = mpc.encrypt(v)
        enc_votes.append(enc_v)

    # 3. Secure Computation (in CRT domain)
    # The network does not see the values, only adding CRT vectors
    print("Computing tally securely in CRT domain...")
    encrypted_tally = enc_votes[0]
    for i in range(1, len(enc_votes)):
        encrypted_tally = mpc.add(encrypted_tally, enc_votes[i])

    # 4. Threshold Decryption
    # Parties collaborate to decrypt the result.
    # If not enough parties agree, this function would fail/timeout.
    result = mpc.decrypt(encrypted_tally)
    
    print(f"\nFinal Tally: {result}")
    print(f"Expected: {sum(votes)}")
    
    if result == sum(votes):
        print("SUCCESS: Secure computation verified.")
    else:
        print("FAILURE: Decryption noise too high or parameters misaligned.")

if __name__ == "__main__":
    main()