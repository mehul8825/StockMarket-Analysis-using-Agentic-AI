import { useState, useEffect } from 'react';
import { useAuth } from '../context/AuthContext.jsx';

function Trading() {
  const [stocks, setStocks] = useState([]);
  const [portfolio, setPortfolio] = useState(null);
  const [trade, setTrade] = useState({ symbol: '', quantity: '', trade_type: 'BUY' });
  const [error, setError] = useState('');
  const [success, setSuccess] = useState('');
  const { api } = useAuth();

  useEffect(() => {
    fetchStocks();
    fetchPortfolio();
  }, []);

  const fetchStocks = async () => {
    try {
      const { data } = await api.get('trading/stocks/');
      setStocks(data);
    } catch (err) {
      setError('Failed to load stocks');
    }
  };

  const fetchPortfolio = async () => {
    try {
      const { data } = await api.get('trading/portfolio/');
      setPortfolio(data);
    } catch (err) {
      setError('Failed to load portfolio');
    }
  };

  const handleTrade = async (e) => {
    e.preventDefault();
    try {
      const { data } = await api.post('trading/trade/', trade);
      setSuccess(data.message);
      setTrade({ symbol: '', quantity: '', trade_type: 'BUY' });
      fetchPortfolio(); // Refresh
    } catch (err) {
      setError(err.response?.data?.error || 'Trade failed');
    }
  };

  return (
    <div className="p-6 max-w-6xl mx-auto">
      <h1 className="text-3xl font-bold mb-6">Trading Dashboard</h1>
      
      {error && <p className="text-red-600 mb-4">{error}</p>}
      {success && <p className="text-green-600 mb-4">{success}</p>}
      
      {/* Portfolio */}
      {portfolio && (
        <div className="bg-blue-50 p-4 rounded-md mb-6">
          <h2 className="text-xl font-semibold mb-2">Portfolio Balance: ${portfolio.balance.toFixed(2)}</h2>
        </div>
      )}

      {/* Stocks List */}
      <div className="mb-6">
        <h2 className="text-xl font-semibold mb-4">Available Stocks</h2>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          {stocks.map((stock) => (
            <div key={stock.id} className="bg-white p-4 rounded-md shadow">
              <h3 className="font-bold">{stock.symbol} - {stock.name}</h3>
              <p className="text-green-600">${stock.price.toFixed(2)}</p>
              <p className="text-sm text-gray-500">Updated: {new Date(stock.last_updated).toLocaleString()}</p>
            </div>
          ))}
        </div>
      </div>

      {/* Trade Form */}
      <form onSubmit={handleTrade} className="bg-white p-6 rounded-md shadow">
        <h2 className="text-xl font-semibold mb-4">Execute Trade</h2>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <select
            value={trade.trade_type}
            onChange={(e) => setTrade({ ...trade, trade_type: e.target.value })}
            className="px-3 py-2 border border-gray-300 rounded-md"
          >
            <option value="BUY">Buy</option>
            <option value="SELL">Sell</option>
          </select>
          <input
            type="text"
            placeholder="Symbol (e.g., AAPL)"
            value={trade.symbol}
            onChange={(e) => setTrade({ ...trade, symbol: e.target.value.toUpperCase() })}
            className="px-3 py-2 border border-gray-300 rounded-md"
            required
          />
          <input
            type="number"
            placeholder="Quantity"
            value={trade.quantity}
            onChange={(e) => setTrade({ ...trade, quantity: e.target.value })}
            className="px-3 py-2 border border-gray-300 rounded-md"
            min="1"
            required
          />
        </div>
        <button type="submit" className="mt-4 w-full bg-green-600 text-white py-2 rounded-md hover:bg-green-700">
          Execute Trade
        </button>
      </form>
    </div>
  );
}

export default Trading;