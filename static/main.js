const { useState, useEffect } = React;

function App() {
  const [chain, setChain] = useState([]);
  const [peers, setPeers] = useState([]);
  const [tx, setTx] = useState({ sender: "", recipient: "", amount: 0 });
  const [log, setLog] = useState("");
  const [peerInput, setPeerInput] = useState("");

  const refresh = () => {
    fetch("/chain").then(r => r.json()).then(data => setChain(data.chain));
    fetch("/peers").then(r => r.json()).then(data => setPeers(data.peers));
  };

  useEffect(() => { refresh(); }, []);

  const sendTx = () => {
    fetch("/transactions/new", {
      method: "POST",
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify(tx),
    })
    .then(r => r.text())
    .then(msg => {
        setLog(msg);
        refresh();
    });
  };

  const mine = () => {
    fetch("/mine").then(r => r.json()).then(data => {
      setLog("Mined new block. Chain length: " + data.chain_length);
      refresh();
    });
  };

  const addPeer = () => {
    fetch("/nodes/register", {
      method: "POST",
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({ nodes: [peerInput] })
    })
    .then(r => r.json())
    .then(_ => {
        setLog("Peer added.");
        refresh();
    });
  };

  const resolve = () => {
    fetch("/nodes/resolve")
    .then(r => r.json())
    .then(data => {
        setLog("Consensus run. Chain replaced: " + data.replaced);
        refresh();
    });
  };

  return (
    <div style={{padding: 20, fontFamily:'sans-serif'}}>
      <h2>Blockchain Node Dashboard</h2>
      <button onClick={mine}>Mine Block</button>
      <button onClick={resolve}>Consensus</button>
      <div>
        <input placeholder="Peer (host:port)" onChange={e => setPeerInput(e.target.value)}/>
        <button onClick={addPeer}>Add Peer</button>
      </div>
      <h3>Send Transaction</h3>
      <input placeholder="Sender" onChange={e => setTx({ ...tx, sender: e.target.value })}/>
      <input placeholder="Recipient" onChange={e => setTx({ ...tx, recipient: e.target.value })}/>
      <input placeholder="Amount" type="number" onChange={e => setTx({ ...tx, amount: parseFloat(e.target.value || 0) })}/>
      <button onClick={sendTx}>Send</button>
      <h3>Peers</h3>
      <ul>
        {peers.map(p => <li key={p}>{p}</li>)}
      </ul>
      <h3>Blockchain</h3>
      <pre style={{maxHeight:400,overflow:'auto',background:'#eee',padding:10}}>{JSON.stringify(chain, null, 2)}</pre>
      <h3>Log</h3>
      <pre>{log}</pre>
    </div>
  );
}

ReactDOM.render(<App/>, document.getElementById("root"));
