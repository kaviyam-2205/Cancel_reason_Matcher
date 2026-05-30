import React, { useState } from "react";
import "./App.css";

function App() {
  const [rawMain, setRawMain] = useState("");
  const [rawSub, setRawSub] = useState("");
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const handleMatch = async () => {
    if (!rawMain.trim() || !rawSub.trim()) {
      setError("Please enter both Main Reason and Sub Reason.");
      return;
    }

    setLoading(true);
    setError(null);
    setResult(null);

    try {
        const response = await fetch(`${process.env.REACT_APP_API_URL}/api/cancel/correct`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          raw_main: rawMain,
          raw_sub: rawSub,
        }),
      });

      const data = await response.json();
      setResult(data);
    } catch (err) {
      setError("Failed to connect to backend. Make sure the server is running.");
    } finally {
      setLoading(false);
    }
  };

  const handleReset = () => {
    setRawMain("");
    setRawSub("");
    setResult(null);
    setError(null);
  };

  return (
    <div className="container">
      <h1 className="title">Cancel Reason Matcher</h1>
      <p className="subtitle">Enter a raw cancel reason — we'll match it to the correct canonical value.</p>

      <div className="card">
        <div className="form-group">
          <label>Main Reason</label>
          <input
            type="text"
            placeholder="e.g. No Acc"
            value={rawMain}
            onChange={(e) => setRawMain(e.target.value)}
          />
        </div>

        <div className="form-group">
          <label>Sub Reason</label>
          <input
            type="text"
            placeholder="e.g. order"
            value={rawSub}
            onChange={(e) => setRawSub(e.target.value)}
          />
        </div>

        {error && <p className="error">{error}</p>}

        <div className="button-group">
          <button className="btn-match" onClick={handleMatch} disabled={loading}>
            {loading ? "Matching..." : "Match Reason"}
          </button>
          <button className="btn-reset" onClick={handleReset}>
            Reset
          </button>
        </div>
      </div>

      {result && (
        <div className="result-card">
          <h2>Match Result</h2>

          <div className="result-row">
            <div className="result-box raw">
              <h3>Raw Input</h3>
              <p><span>Main:</span> {result.raw_main}</p>
              <p><span>Sub:</span> {result.raw_sub}</p>
            </div>

            <div className="arrow">→</div>

            <div className="result-box matched">
              <h3>Matched Output</h3>
              <p><span>Main:</span> {result.matched_main}</p>
              <p><span>Sub:</span> {result.matched_sub}</p>
            </div>
          </div>

          {result.note && (
            <p className="note">⚠️ {result.note}</p>
          )}
        </div>
      )}
    </div>
  );
}

export default App;