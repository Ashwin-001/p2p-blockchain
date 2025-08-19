import hashlib
import json
import time
import threading
from uuid import uuid4
from flask import Flask, jsonify, request, render_template
import requests

app = Flask(__name__)

# === Blockchain Structures ===
class Blockchain:
    def __init__(self):
        self.chain = []
        self.current_transactions = []
        self.nodes = set()

        # Genesis block
        self.new_block(previous_hash='1', proof=100)

    def register_node(self, address):
        self.nodes.add(address)

    def valid_chain(self, chain):
        last_block = chain[0]
        curr_index = 1
        while curr_index < len(chain):
            block = chain[curr_index]
            if block['previous_hash'] != self.hash(last_block):
                return False
            if not self.valid_proof(last_block['proof'], block['proof'], self.hash(last_block)):
                return False
            last_block = block
            curr_index += 1
        return True

    def resolve_conflicts(self):
        neighbours = self.nodes
        new_chain = None

        max_length = len(self.chain)
        for node in neighbours:
            try:
                response = requests.get(f'http://{node}/chain')
                if response.status_code == 200:
                    length = response.json()['length']
                    chain = response.json()['chain']
                    if length > max_length and self.valid_chain(chain):
                        max_length = length
                        new_chain = chain
            except:
                continue

        if new_chain:
            self.chain = new_chain
            return True
        return False

    def new_block(self, proof, previous_hash=None):
        block = {
            'index': len(self.chain) + 1,
            'timestamp': time.time(),
            'transactions': self.current_transactions,
            'proof': proof,
            'previous_hash': previous_hash or self.hash(self.chain[-1]),
        }
        self.current_transactions = []
        self.chain.append(block)
        return block

    def new_transaction(self, sender, recipient, amount):
        # Simple validation: sender & recipient must be provided; amount > 0
        if not sender or not recipient or amount <= 0:
            return None
        self.current_transactions.append({
            'sender': sender,
            'recipient': recipient,
            'amount': amount,
        })
        return self.last_block['index'] + 1

    @property
    def last_block(self):
        return self.chain[-1]

    @staticmethod
    def hash(block):
        block_string = json.dumps(block, sort_keys=True).encode()
        return hashlib.sha256(block_string).hexdigest()

    def proof_of_work(self, last_proof, last_hash):
        proof = 0
        while not self.valid_proof(last_proof, proof, last_hash):
            proof += 1
        return proof

    @staticmethod
    def valid_proof(last_proof, proof, last_hash):
        guess = f'{last_proof}{proof}{last_hash}'.encode()
        return hashlib.sha256(guess).hexdigest()[:4] == "0000"

blockchain = Blockchain()
node_identifier = str(uuid4()).replace('-', '')

# === Flask API Endpoints ===

@app.route('/mine', methods=['GET'])
def mine():
    blockchain.resolve_conflicts()  # Optionally sync before mining
    last_block = blockchain.last_block
    last_proof = last_block['proof']
    last_hash = blockchain.hash(last_block)
    proof = blockchain.proof_of_work(last_proof, last_hash)

    # Reward miner
    blockchain.new_transaction(sender="0", recipient=node_identifier, amount=1)
    block = blockchain.new_block(proof, last_hash)

    # Announce new block to peers (fire and forget)
    def announce_block():
        for peer in blockchain.nodes:
            try:
                requests.post(f'http://{peer}/receive_block', json=block)
            except:
                continue
    threading.Thread(target=announce_block).start()

    return jsonify({
        'message': "New Block Forged",
        'block': block,
        'chain_length': len(blockchain.chain),
    }), 200

@app.route('/transactions/new', methods=['POST'])
def new_transaction():
    values = request.get_json()
    required = ['sender', 'recipient', 'amount']
    if not all(k in values for k in required):
        return "Missing transaction fields", 400
    index = blockchain.new_transaction(values['sender'], values['recipient'], values['amount'])
    if not index:
        return "Invalid transaction", 400
    return jsonify({'message': f'Transaction will be added to block {index}'}), 201

@app.route('/chain', methods=['GET'])
def full_chain():
    return jsonify({
        'chain': blockchain.chain,
        'length': len(blockchain.chain),
    }), 200

@app.route('/nodes/register', methods=['POST'])
def register_nodes():
    values = request.get_json()
    nodes = values.get('nodes')
    if nodes is None or not isinstance(nodes, list):
        return "Error: Please supply a list of nodes.", 400
    for node in nodes:
        blockchain.register_node(node)
    return jsonify({'message': 'Nodes registered', 'total_nodes': list(blockchain.nodes)}), 201

@app.route('/nodes/resolve', methods=['GET'])
def consensus():
    replaced = blockchain.resolve_conflicts()
    result = {
        'chain': blockchain.chain,
        'replaced': replaced,
        'total_nodes': list(blockchain.nodes),
    }
    return jsonify(result), 200

@app.route('/peers', methods=['GET'])
def peers():
    return jsonify({'peers': list(blockchain.nodes)}), 200

@app.route('/receive_block', methods=['POST'])
def receive_block():
    block = request.get_json()
    if block['previous_hash'] != blockchain.hash(blockchain.last_block):
        return "Block rejected: hash mismatch", 400
    blockchain.chain.append(block)
    blockchain.current_transactions = []  # Assume sync
    return "Block accepted", 201

@app.route('/')
def index():
    return render_template('index.html')

# Run Flask with dynamic port option
if __name__ == '__main__':
    import sys
    port = 5000
    if len(sys.argv) > 1:
        port = int(sys.argv[1])
    app.run(host='0.0.0.0', port=port, debug=True)
