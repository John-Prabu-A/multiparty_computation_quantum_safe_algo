from .math_engine import CRTEngine
from .crypto_core import LWEEngine
import numpy as np

class VirtualParty:
    """
    Novelty C: Virtualization.
    Represents a 'Committee' of physical nodes acting as one entity.
    """
    def __init__(self, id, public_matrix_A):
        self.id = id
        self.public_A = public_matrix_A
        
        self.secret_share, self.public_share_b = LWEEngine.generate_safe_share(self.public_A)
        
        # Convert public share to CRT form for efficient storage/transmission
        self.public_share_b_crt = CRTEngine.to_crt(self.public_share_b)

    def get_public_key_share(self):
        """Broadcasts the public key share."""
        return self.public_share_b

    def compute_decryption_share(self, ciphertext_c1_crt):
        """
        Participate in threshold decryption.
        Input: Ciphertext component c1 (in CRT form).
        Output: Partial decryption share (with smudging noise).
        """
        # 1. Reconstruct c1 from CRT
        # c1 is likely > 2^64, so it is a Python 'int', not a C-long.
        c1 = CRTEngine.from_crt(ciphertext_c1_crt)
        
        # 2. Perform LWE decryption step + Smudging
        if np.isscalar(c1):
            # --- FIX: dtype=object ---
            # NumPy cannot store 128-bit integers in standard arrays.
            # We must explicitly use dtype=object to store Python integers.
            c1 = np.full(self.secret_share.shape, c1, dtype=object)
            
        dec_share = LWEEngine.partial_decrypt(c1, self.secret_share)
        return dec_share

class NetworkOrchestrator:
    """Simulates the asynchronous network of committees."""
    def __init__(self, num_committees):
        self.public_A = LWEEngine.sample_public_matrix_A()
        self.committees = [VirtualParty(i, self.public_A) for i in range(num_committees)]
        
        # Aggregate Global Public Key
        sample_share = self.committees[0].get_public_key_share()
        
        # Ensure this array can hold large numbers if summation grows
        self.global_b = np.zeros_like(sample_share, dtype=object)
        
        for c in self.committees:
            self.global_b += c.get_public_key_share()
            
    def get_global_pk(self):
        return (self.public_A, self.global_b)

    def request_decryption(self, ciphertext):
        """
        Orchestrates the gathering of decryption shares from committees.
        """
        c1_crt, c2_crt = ciphertext
        
        shares = []
        # In async setting, we would wait for (N-t) committees. 
        for committee in self.committees:
            shares.append(committee.compute_decryption_share(c1_crt))
            
        return sum(shares)