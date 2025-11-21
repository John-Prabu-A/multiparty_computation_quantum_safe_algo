import streamlit as st
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
import time

# Import your module
from pqmpc.api import PQMPCContext
from pqmpc.settings import SMALL_PRIMES, LWE_N, GLOBAL_MODULUS, SCALE_FACTOR

# --- Page Configuration ---
st.set_page_config(
    page_title="Quantum-Safe CBDC Settlement",
    page_icon="🏦",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- Custom CSS for "Cyber" Look ---
st.markdown("""
<style>
    .stApp { background-color: #0e1117; color: #c9d1d9; }
    .stButton>button { background-color: #238636; color: white; border: none; }
    .stSuccess { background-color: #2ea043; color: white; }
    .metric-card {
        background-color: #161b22;
        padding: 20px;
        border-radius: 10px;
        border: 1px solid #30363d;
        text-align: center;
    }
    h1, h2, h3 { color: #58a6ff; }
</style>
""", unsafe_allow_html=True)

# --- State Management ---
if 'mpc' not in st.session_state:
    st.session_state.mpc = None
if 'ledger' not in st.session_state:
    st.session_state.ledger = []
if 'encrypted_pool' not in st.session_state:
    st.session_state.encrypted_pool = None

# --- Helper Functions ---
@st.cache_resource
def initialize_system():
    """Initializes the MPC system. Cached to avoid re-running KeyGen."""
    return PQMPCContext(num_parties=5)

def visualize_matrix_slice(crt_vector, title):
    """Visualizes a slice of the encrypted vector as a heatmap."""
    # Flatten first component of CRT vector for visualization
    # Just take the first prime's residue vector
    data = np.array(crt_vector[0][:100]) 
    # Reshape for 10x10 grid visualization
    grid = data.reshape(10, 10)
    
    fig = px.imshow(grid, 
                    color_continuous_scale='Viridis', 
                    title=title,
                    labels=dict(color="Residue Value"))
    fig.update_layout(width=300, height=300, margin=dict(l=20, r=20, t=40, b=20))
    return fig

# --- SIDEBAR ---
with st.sidebar:
    st.title("🔐 System Status")
    
    if st.session_state.mpc is None:
        st.warning("System Offline")
        if st.button("Boot Quantum-Safe Network"):
            with st.spinner("Initializing Virtual Committees & Rejection Sampling..."):
                st.session_state.mpc = initialize_system()
            st.success("System Online")
            st.rerun()
    else:
        st.success(f"● System Online")
        st.info(f"Security Level: LWE-{LWE_N}")
        st.markdown(f"**Modulus Size:** ~{len(str(GLOBAL_MODULUS))*3} bits")
        st.markdown(f"**Scale Factor:** $10^9$")
        
        if st.button("Reset Simulation"):
            st.session_state.ledger = []
            st.session_state.encrypted_pool = None
            st.rerun()

# --- TABS ---
tab1, tab2, tab3 = st.tabs(["🏦 CBDC Settlement Demo", "🧠 Algorithm Visualizer", "📜 Architecture & Novelty"])

# ==========================================
# TAB 1: BANKING DEMO
# ==========================================
with tab1:
    st.title("Quantum-Safe Inter-Bank Clearing House")
    st.markdown("### Use Case: Blind Net Settlement")
    st.markdown("Banks submit transaction volumes. The Central Bank calculates the total liquidity requirement **without seeing individual bank data**.")

    if st.session_state.mpc:
        col1, col2, col3 = st.columns([1, 1, 2])
        
        with col1:
            st.subheader("1. Submit Transaction")
            bank_name = st.selectbox("Select Bank", ["Bank of America", "Barclays", "Deutsche Bank", "JP Morgan"])
            amount = st.number_input("Liquidity Injection ($ Million)", min_value=0, value=10, step=10)
            
            if st.button("Encrypt & Submit Transaction"):
                with st.spinner("Encrypting with LWE..."):
                    # 1. Encrypt
                    enc_val = st.session_state.mpc.encrypt(amount)
                    
                    # 2. Homomorphic Addition (Aggregation)
                    if st.session_state.encrypted_pool is None:
                        st.session_state.encrypted_pool = enc_val
                    else:
                        st.session_state.encrypted_pool = st.session_state.mpc.add(
                            st.session_state.encrypted_pool, enc_val
                        )
                    
                    # 3. Log (for display only, in reality this is hidden)
                    st.session_state.ledger.append({"Bank": bank_name, "Amount": amount})
                    st.toast(f"Transaction from {bank_name} encrypted and added to pool.")

        with col2:
            st.subheader("2. Encrypted Mempool")
            if st.session_state.ledger:
                st.markdown(f"**Transactions in Pool:** {len(st.session_state.ledger)}")
                st.markdown("The network sees this:")
                
                # Visualize the current encrypted pool state
                if st.session_state.encrypted_pool:
                    fig = visualize_matrix_slice(st.session_state.encrypted_pool[0], "Current Global Ciphertext State")
                    st.plotly_chart(fig, use_container_width=True)
                    st.caption("Visual representation of the LWE vector (First CRT prime component). To an attacker, this is just random noise.")
            else:
                st.info("Mempool Empty")

        with col3:
            st.subheader("3. Final Settlement")
            st.markdown("The Central Bank requests **Threshold Decryption** from the Virtual Committees.")
            
            if st.button("Execute Net Settlement"):
                if st.session_state.encrypted_pool:
                    with st.spinner("Gathering shares from Virtual Parties..."):
                        time.sleep(1) # Dramatic pause
                        
                        # Decrypt
                        result = st.session_state.mpc.decrypt(st.session_state.encrypted_pool)
                        
                        # Calculate Expected (Truth)
                        expected = sum([x['Amount'] for x in st.session_state.ledger])
                        
                        st.divider()
                        r_col1, r_col2 = st.columns(2)
                        with r_col1:
                            st.markdown("<div class='metric-card'><h3>Decrypted Total</h3><h1>$" + str(result) + "M</h1></div>", unsafe_allow_html=True)
                        with r_col2:
                            if result == expected:
                                st.markdown("<div class='metric-card' style='border-color: green;'><h3>Integrity Check</h3><h1 style='color: green;'>PASSED</h1></div>", unsafe_allow_html=True)
                            else:
                                st.error("Decryption Failed - Noise Overflow")
                else:
                    st.error("No data to settle.")
                    
        # Show History
        if st.checkbox("Show Plaintext Ledger (Debug Mode)"):
            st.table(pd.DataFrame(st.session_state.ledger))

# ==========================================
# TAB 2: ALGORITHM VISUALIZER
# ==========================================
with tab2:
    st.title("Under the Hood: The 3 Novelties")
    
    # --- NOVELTY A: CRT ---
    st.header("1. Novelty A: Composite Modulus & CRT")
    st.markdown("Instead of calculating on massive 256-bit integers (slow), we break numbers into a **Residue Number System (RNS)** using small primes. This allows **SIMD** parallel processing.")
    
    input_num = st.number_input("Enter a large number to visualize CRT:", value=123456789)
    residues = [input_num % p for p in SMALL_PRIMES]
    
    chart_data = pd.DataFrame({
        "Prime Modulus": [str(p) for p in SMALL_PRIMES],
        "Residue Value": residues
    })
    
    st.bar_chart(chart_data, x="Prime Modulus", y="Residue Value")
    st.caption("The CPU computes 16 of these small bars in parallel, rather than one giant number.")

    st.divider()

    # --- NOVELTY B: REJECTION SAMPLING ---
    st.header("2. Novelty B: Rejection Sampling")
    st.markdown("To ensure active security without heavy Zero-Knowledge Proofs, we discard key shares that fall into the 'statistical tails'.")
    
    col_b1, col_b2 = st.columns(2)
    with col_b1:
        # Visualize Gaussian vs Uniform Cutoff
        x = np.random.normal(0, 10, 1000)
        fig_hist = go.Figure()
        fig_hist.add_trace(go.Histogram(x=x, name="Raw Gaussian", marker_color='red', opacity=0.5))
        
        # The "Accepted" range
        accepted = [i for i in x if -5 < i < 5]
        fig_hist.add_trace(go.Histogram(x=accepted, name="Accepted (Safe)", marker_color='green'))
        
        fig_hist.update_layout(title="Rejection Sampling Visualization", barmode='overlay')
        st.plotly_chart(fig_hist, use_container_width=True)
    
    with col_b2:
        st.markdown("""
        **The Logic:**
        1. Generate Random Noise.
        2. Check if `abs(noise) > Boundary`.
        3. If **True**: ❌ REJECT (Throw away).
        4. If **False**: ✅ ACCEPT.
        
        This flattens the probability curve, making it impossible for an attacker to analyze the statistical shape of our keys.
        """)

    st.divider()

    # --- NOVELTY C: VIRTUAL PARTIES ---
    st.header("3. Novelty C: Party Virtualization")
    st.markdown("To scale to 1000s of banks, we don't connect everyone to everyone. We form **Committees**.")
    
    nodes = []
    edges = []
    # Create a mock graph
    committees = ["Committee A", "Committee B", "Committee C"]
    for i, c in enumerate(committees):
        nodes.append(c)
        # Nodes inside
        for j in range(3):
            node_name = f"Node {i}-{j}"
            nodes.append(node_name)
            edges.append((node_name, c))
            
    # Simple visual representation (Text based for stability)
    st.info("Topology Visualization")
    c1, c2, c3 = st.columns(3)
    with c1:
        st.markdown("### 🏛️ Committee A")
        st.markdown("├─ 💻 Node 1\n├─ 💻 Node 2\n└─ 💻 Node 3")
    with c2:
        st.markdown("### 🏛️ Committee B")
        st.markdown("├─ 💻 Node 4\n├─ 💻 Node 5\n└─ 💻 Node 6")
    with c3:
        st.markdown("### 🏛️ Committee C")
        st.markdown("├─ 💻 Node 7\n├─ 💻 Node 8\n└─ 💻 Node 9")
        
    st.markdown("**Result:** The network traffic is reduced from $N^2$ to $O(N)$.")

# ==========================================
# TAB 3: WHITEPAPER / ARCHITECTURE
# ==========================================
with tab3:
    st.title("Architecture & Security Design")
    
    st.markdown("""
    ### 🛡️ Why is this Quantum Safe?
    This system is built on **Lattice-Based Cryptography**, specifically the **Learning With Errors (LWE)** problem.
    
    *   **Classical Attack:** Requires factoring large numbers (RSA). Quantum computers solve this easily (Shor's Algorithm).
    *   **Lattice Attack:** Requires finding the shortest vector in a 2048-dimensional grid. There is **no known Quantum Algorithm** to solve this efficiently.
    
    ### 🏗️ System Architecture
    
    1.  **Math Layer (RNS/CRT):**
        *   Breaks 256-bit integers into 16-bit residues.
        *   Enables fast SIMD operations on standard CPUs.
    
    2.  **Crypto Layer (LWE + Rejection Sampling):**
        *   Generates Distributed Keys.
        *   Uses Rejection Sampling to guarantee **Active Security** (Malicious tolerance) without ZKPs.
        *   Uses "Smudging" to perform safe partial decryptions.
        
    3.  **Network Layer (Virtualization):**
        *   Nodes elect "Committees".
        *   Computation happens between Committees.
        *   Provides Linear Scalability.
        
    ### 📊 Parameter Selection (Production Grade)
    
    | Parameter | Value | Reason |
    | :--- | :--- | :--- |
    | **Dimension (N)** | 2048 | Hardness against Lattice Reduction attacks. |
    | **Modulus (Q)** | ~256 bits | Supports high noise growth and large scale factors ($10^9$). |
    | **Scale Factor** | $10^9$ | Ensures Signal > Noise for correct decryption. |
    
    ### 🚀 Conclusion
    This architecture provides a **Modular, Scalable, and Quantum-Resistant** foundation for the future of secure distributed finance.
    """)