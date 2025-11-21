import { useState } from "react";
import { useNavigate } from "react-router-dom";
import "./Home.css";
import dashboardBg from "../images/dashboard.jpg";
import TickerInput from "../components/TickerInput";

function Home() {
  const [ticker, setTicker] = useState("");
  const [startDate, setStartDate] = useState("");
  const [endDate, setEndDate] = useState("");
  const [error, setError] = useState("");
  const navigate = useNavigate();

  const handleSubmit = (e) => {
    e.preventDefault();

    if (!ticker || !startDate || !endDate) {
      setError("Please fill all fields");
      return;
    }
    if (new Date(startDate) > new Date(endDate)) {
      setError("Start date must be before end date");
      return;
    }

    setError("");
    navigate(
      `/analysis?ticker=${ticker.toUpperCase()}&start=${startDate}&end=${endDate}`
    );
  };

  return (
    <div className="home-container">
      {/* Background */}
      <div className="home-background">
        <img
          src={dashboardBg}
          alt="Stock Market Dashboard"
          className="background-image"
        />
        <div className="background-overlay"></div>
      </div>

      {/* Content */}
      <div className="home-content">
        <div className="form-container">
          <h1 className="form-title">Stock Analysis Dashboard</h1>

          <form onSubmit={handleSubmit} className="home-form">
            {error && <p className="form-error">{error}</p>}

            {/* ✅ Ticker Input with Suggestions */}
            <TickerInput ticker={ticker} setTicker={setTicker} />

            {/* Start Date */}
            <div className="input-group">
              <label className="input-label">Start Date</label>
              <input
                type="date"
                value={startDate}
                onChange={(e) => setStartDate(e.target.value)}
                className="form-input"
                required
              />
            </div>

            {/* End Date */}
            <div className="input-group">
              <label className="input-label">End Date</label>
              <input
                type="date"
                value={endDate}
                onChange={(e) => setEndDate(e.target.value)}
                className="form-input"
                required
              />
            </div>

            {/* Submit */}
            <button type="submit" className="submit-button">
              Analyze Stock
            </button>
          </form>

          <p className="form-footer">Powered by yFinance & AI Insights</p>
        </div>
      </div>
    </div>
  );
}

export default Home;
  