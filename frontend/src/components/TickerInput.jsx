import { useState, useRef, useEffect } from "react";

            // <TickerInput ticker={ticker} setTicker={setTicker} />

function TickerInput({ ticker, setTicker }) {
  const [suggestions, setSuggestions] = useState([]);
  const [loading, setLoading] = useState(false);
  const containerRef = useRef(null);
  let debounceTimer = useRef(null);

  // Hide dropdown when clicking outside
  useEffect(() => {
    const handleClickOutside = (event) => {
      if (containerRef.current && !containerRef.current.contains(event.target)) {
        setSuggestions([]);
      }
    };
    document.addEventListener("mousedown", handleClickOutside);
    return () => document.removeEventListener("mousedown", handleClickOutside);
  }, []);

  // Fetch suggestions from API (with debounce)
  const fetchSuggestions = (query) => {
    clearTimeout(debounceTimer.current);
    if (!query.trim()) {
      setSuggestions([]);
      return;
    }

    debounceTimer.current = setTimeout(async () => {
      setLoading(true);
      try {
        const res = await fetch(`http://127.0.0.1:8000/api/stocks/lookup/?query=${query}`);
        const data = await res.json();

        // ✅ Convert object {symbol: name} → array [{symbol, name}]
        const results = data.results
          ? Object.entries(data.results).map(([symbol, name]) => ({ symbol, name }))
          : [];

        setSuggestions(results);
      } catch (err) {
        console.error("Error fetching suggestions:", err);
      }
      setLoading(false);
    }, 400);
  };

  return (
    <div className="input-group" ref={containerRef} style={{ position: "relative" }}>
      <input
        type="text"
        placeholder="Enter stock ticker or company name"
        value={ticker}
        onChange={(e) => {
          setTicker(e.target.value);
          fetchSuggestions(e.target.value);
        }}
        className="form-input"
        required
      />

      {loading && <div className="suggestions-loading">Loading...</div>}

      {suggestions.length > 0 && (
        <ul className="suggestions-list">
          {suggestions.map((item, i) => (
            <li
              key={i}
              onClick={() => {
                setTicker(item.symbol);
                setSuggestions([]);
              }}
            >
              <strong>{item.symbol}</strong> — {item.name}
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}

export default TickerInput;
