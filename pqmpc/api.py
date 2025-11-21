import numpy as np
from .settings import SCALE_FACTOR, GLOBAL_MODULUS
from .math_engine import CRTEngine
from .network import NetworkOrchestrator

class PQMPCContext:
    def __init__(self, num_parties=5):
        print(f"[Init] Forming {num_parties} Virtual Parties (Committees)...")
        self.network = NetworkOrchestrator(num_parties)
        self.pk = self.network.get_global_pk()
        print("[Init] Distributed Key Generation complete via Rejection Sampling.")

    def encrypt(self, message):
        """Encrypts an integer input."""
        A, b = self.pk
        
        # Standard LWE Encryption logic
        # c1 = A^T * r + e1
        # c2 = b^T * r + e2 + m * (Q/2)  <-- Simplified encoding
        
        r = np.random.randint(0, 2, size=len(b)) # Binary random vector
        e1 = np.random.randint(-1, 2, size=len(b))
        e2 = np.random.randint(-1, 2)
        
        # Math: c1
        c1 = np.dot(A.T, r) + e1
        
        # Math: c2
        # Scale message to be significant against noise
        scaled_m = message * SCALE_FACTOR
        c2 = np.dot(b, r) + e2 + scaled_m
        
        # Convert to CRT form for the "MPC Engine"
        return (CRTEngine.to_crt(c1), CRTEngine.to_crt(c2))

    def add(self, ct_x, ct_y):
        """Homomorphic Addition (Linear)."""
        # Component-wise addition in CRT domain
        c1_new = CRTEngine.add(ct_x[0], ct_y[0])
        c2_new = CRTEngine.add(ct_x[1], ct_y[1])
        return (c1_new, c2_new)

    def decrypt(self, ciphertext):
        """Threshold Decryption."""
        c1_crt, c2_crt = ciphertext
        
        # 1. Gather noisy shares from Virtual Parties
        # sum_shares = s * c1 + noise
        aggregated_shares = self.network.request_decryption(ciphertext)
        
        # 2. Reconstruct c2
        c2_val = CRTEngine.from_crt(c2_crt)
        
        # 3. Decrypt: M = c2 - sum_shares
        # (In LWE: c2 - s*c1 approx equals Message + Error)
        approx_m = c2_val - aggregated_shares
        
        # 4. Remove Noise / Scaling
        # This handles the wrapping modulo Q
        approx_m = approx_m % GLOBAL_MODULUS
        if approx_m > GLOBAL_MODULUS / 2:
            approx_m -= GLOBAL_MODULUS
            
        # Round to nearest scaling factor
        message = round(approx_m / SCALE_FACTOR)
        return int(message)