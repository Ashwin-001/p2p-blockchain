# P2P Blockchain Simulation

## How to Run

1. **Install dependencies:**  
   pip install flask requests

2. **Run multiple nodes:**  
   Open several terminals:  
   python app.py 5000  
   python app.py 5001  
   (etc)

3. **Open browser:**  
   Visit http://localhost:5000/ and http://localhost:5001/

4. **Register peers:**  
   Use the Dashboard ("Add Peer") to register each node's address with others (e.g., 127.0.0.1:5001).

5. **Send transactions, mine, and resolve consensus!**

## Features

- Peer discovery & registration (`/nodes/register`)
- Proof-of-work mining (`/mine`)
- Consensus algorithm (longest chain, `/nodes/resolve`)
- React dashboard displaying blockchain and peers
- Transaction validation


