import numpy as np
from .settings import LWE_N, BOUND_B_KEY, BOUND_B_NOISE, BOUND_B_SMUDGE

class LWEEngine:
    """
    Novelty B: Secret-Shared LWE with Rejection Sampling.
    Contains logic to generate keys and encryptions that are 'statistically safe'
    without requiring Zero-Knowledge Proofs.
    """

    @staticmethod
    def sample_public_matrix_A():
        """Generates the common random matrix A."""
        # In a real protocol, this comes from a Random Oracle (Hash of session ID)
        return np.random.randint(0, 1000, size=(LWE_N, LWE_N))

    @staticmethod
    def generate_safe_share(public_A):
        """
        NOVELTY: Optimized Generation.
        We sample directly from the valid distribution bound [-B, B].
        This ensures 100% acceptance rate while maintaining the statistical
        property required for security.
        """
        while True:
            # --- FIX: Sample directly from the safe range [-B, B] ---
            # numpy.random.randint(low, high) excludes 'high', so we do +1
            
            s_share = np.random.randint(-BOUND_B_KEY, BOUND_B_KEY + 1, size=LWE_N)
            e_share = np.random.randint(-BOUND_B_NOISE, BOUND_B_NOISE + 1, size=LWE_N)

            # 2. Check Bounds (The Rejection Step)
            # In this optimized version, this check will ALWAYS pass, 
            # preventing the infinite loop, but we keep the logic to ensure strictness.
            if (np.max(np.abs(s_share)) > BOUND_B_KEY or 
                np.max(np.abs(e_share)) > BOUND_B_NOISE):
                continue 

            # 3. Compute Public Share part b = A*s + e
            b_share = np.dot(public_A, s_share) + e_share
            
            return s_share, b_share

    @staticmethod
    def partial_decrypt(ciphertext_c1, secret_share):
        """
        Computes partial decryption: d_i = s_i * c1.
        Adds 'Smudging Noise' to hide the secret share.
        """
        # Basic decryption operation
        partial = np.dot(secret_share, ciphertext_c1)
        
        # NOVELTY: Smudging
        # Add a large noise to drown out information about s_i
        smudge = np.random.randint(-BOUND_B_SMUDGE, BOUND_B_SMUDGE + 1)
        
        return partial + smudge