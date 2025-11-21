import React, {
  useState,
  useEffect,
  useCallback,
  useContext,
  createContext,
} from "react";
import { useNavigate, useSearchParams } from "react-router-dom";
import Plot from "react-plotly.js";
import {
  RefreshCcw,
  DollarSign,
  Activity,
  BarChart2,
  Hash,
  Percent,
  BookOpen,
  FileText,
  BarChart,
  Newspaper,
  TrendingUp,
  ChartPie,
  AlertCircle,
  Users,
  Building,
  Target,
  BarChart3,
  TrendingDown,
  Minus,
} from "lucide-react";

// --- START: Auth Context (Unchanged) ---
const AuthContext = createContext(null);
const useAuth = () => {
  const ctx = useContext(AuthContext);
  if (!ctx) {
    return { user: { uid: "mock-user-123", email: "mock@example.com" } };
  }
  return ctx;
};
// --- END: Auth Context ---

// --- START: StyledCard Component (Unchanged) ---
const StyledCard = ({ title, children, icon: Icon, className = "" }) => (
  <div
    className={`bg-gray-800/70 border border-gray-700/50 rounded-2xl p-6 backdrop-blur-lg shadow-xl transition-all duration-300 hover:border-gray-600 ${className}`}
  >
    {title && (
      <div className="flex items-center gap-3 mb-4 border-b border-gray-700 pb-3">
        {Icon && <Icon className="w-5 h-5 text-indigo-400" />}
        <h3 className="text-xl font-semibold text-white">{title}</h3>
      </div>
    )}
    <div className="h-full">{children}</div>
  </div>
);
// --- END: StyledCard Component ---

// --- START: Chart Component (Unchanged) ---
const Chart = ({ title, data, type = "bar" }) => {
  if (!Array.isArray(data) || data.length === 0) {
    return (
      <StyledCard title={title} icon={BarChart}>
        <p className="text-gray-500 italic flex items-center justify-center h-full">
          Chart data is unavailable or empty.
        </p>
      </StyledCard>
    );
  }
  const x = data.map((d) => d.x ?? null);
  const y = data.map((d) => (typeof d.y === "number" ? d.y : null));
  return (
    <StyledCard title={title} icon={BarChart}>
      <Plot
        data={[
          {
            x,
            y,
            type,
            marker: { color: "#6366f1" },
            hoverinfo: "x+y",
          },
        ]}
        layout={{
          title: "",
          paper_bgcolor: "rgba(0,0,0,0)",
          plot_bgcolor: "rgba(0,0,0,0)",
          font: { color: "white" },
          xaxis: { gridcolor: "#4b5563" },
          yaxis: { gridcolor: "#4b5563", title: "Value (INR)" },
          height: 300,
          margin: { l: 70, r: 20, t: 20, b: 50 },
        }}
        style={{ width: "100%", height: "100%" }}
        config={{ displayModeBar: false, responsive: true }}
      />
    </StyledCard>
  );
};
// --- END: Chart Component ---

// --- 🌟 START: FIXED FinancialAnalysisContent Component ---
const FinancialAnalysisContent = ({
  data,
  ticker,
  loading,
  normalizedIncomeStatement,
  normalizedBalanceSheet,
  normalizedCashFlow,
  revenueChartData,
}) => {
  if (loading) {
    return (
      <div className="flex items-center justify-center h-96">
        <RefreshCcw className="animate-spin w-8 h-8 mr-3 text-indigo-400" />
        <span className="text-xl text-gray-300">Loading Financial Data...</span>
      </div>
    );
  }

  if (!data || !data.ratios) {
    return (
      <StyledCard title="Error" icon={Activity}>
        <div className="text-center text-red-400">
          <p className="text-lg font-semibold">
            Financial data structure is invalid or empty.
          </p>
          <p>Unable to render analysis.</p>
        </div>
      </StyledCard>
    );
  }

  // Helper to format values
  const formatValue = (key, value) => {
    if (value === null || typeof value === "undefined") return "N/A";
    if (typeof value !== "number") return String(value);

    const keyLower = key.toLowerCase();

    // Growth/Margin keys are already percentages from your backend
    if (keyLower.includes("growth") || keyLower.includes("margin")) {
      return `${value.toFixed(2)}%`;
    }

    // Ratio keys are not percentages, so we multiply
    if (
      keyLower.includes("ratio") ||
      keyLower.includes("roe") ||
      keyLower.includes("roa") ||
      keyLower.includes("yield")
    ) {
      return `${(value * 100).toFixed(2)}%`;
    }

    // Format large currency numbers
    if (Math.abs(value) > 10000000)
      return `₹${(value / 10000000).toFixed(2)} Cr`;
    if (Math.abs(value) > 100000) return `₹${(value / 100000).toFixed(2)} L`;

    // Default formatting for other numbers
    return value.toFixed(2);
  };

  // Renders the data tables
  const renderDataTable = (title, dataArray, icon) => {
    if (!Array.isArray(dataArray) || dataArray.length === 0) {
      return (
        <StyledCard title={title} icon={icon}>
          <p className="text-gray-400">No {title} data available.</p>
        </StyledCard>
      );
    }
    if (typeof dataArray[0] !== "object" || dataArray[0] === null) {
      return (
        <StyledCard title={title} icon={icon}>
          <p className="text-gray-400">No structured {title} data available.</p>
        </StyledCard>
      );
    }
    const headers = Object.keys(dataArray[0]);
    return (
      <StyledCard title={title} icon={icon}>
        <div className="overflow-x-auto max-h-96">
          <table className="min-w-full divide-y divide-gray-700">
            <thead className="bg-gray-900/50 sticky top-0">
              <tr>
                {headers.map((header, idx) => (
                  <th
                    key={idx}
                    className="px-4 py-3 text-left text-xs font-medium text-indigo-300 uppercase tracking-wider"
                  >
                    {header
                      .replace(/_/g, " ")
                      .replace(/([A-Z])/g, " $1")
                      .trim()}
                  </th>
                ))}
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-800">
              {dataArray.map((row, rowIndex) => (
                <tr
                  key={rowIndex}
                  className="hover:bg-gray-700/50 transition duration-150"
                >
                  {headers.map((header, colIndex) => (
                    <td
                      key={colIndex}
                      className="px-4 py-3 whitespace-nowrap text-sm text-gray-300 font-mono"
                    >
                      {/* Format numbers, leave strings/N/A as is */}
                      {typeof row[header] === "number"
                        ? formatValue(header, row[header])
                        : row[header] || "N/A"}
                    </td>
                  ))}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </StyledCard>
    );
  };

  // --- ✅ FIXED: Mapped React keys to your Python service keys ---
  const allRatios = {
    "Price To Earnings Ratio": data.ratios?.["Trailing P/E"],
    "Price To Book Ratio": data.ratios?.["Price/Book Ratio"],
    "Debt To Equity Ratio": data.ratios?.["Debt-to-Equity"],
    "Revenue Growth (YoY)": data.revenue_growth,
    "Net Income Growth (YoY)": data.net_income_growth,
    "EPS Growth (YoY)": data.eps_growth,
    "Operating Margin": data.operating_margin,
    "Return on Equity (ROE)": data.ratios?.["Return on Equity (ROE)"],
  };

  const otherFundamentals = {
    // These keys are NOT in your financial_analysis.py's other_fundamentals dict
    // They will correctly show "N/A" until the backend developer adds them.
    "Market Cap": data.other_fundamentals?.marketCap,
    "Current Price": data.other_fundamentals?.currentPrice,
    "52 Week High": data.other_fundamentals?.fiftyTwoWeekHigh,
    "52 Week Low": data.other_fundamentals?.fiftyTwoWeekLow,
    // This key IS in your backend service
    "Dividend Yield": data.other_fundamentals?.["Dividend Yield"],
  };

  const balanceSheetMetrics = {
    // "totalAssets" is NOT in your backend service's dict
    "Total Assets": data.balance_sheet_metrics?.totalAssets,
    // These keys ARE in your backend service
    "Total Debt": data.balance_sheet_metrics?.["Total Debt"],
    "Total Equity": data.balance_sheet_metrics?.["Total Equity"],
    "Cash & Equivalents": data.balance_sheet_metrics?.["Cash and Equivalents"],
  };
  // --- ✅ END OF FIX ---

  // Helper for rendering the key-value cards
  const renderKeyValues = (dataObj) => (
    <dl className="space-y-2">
      {Object.entries(dataObj).map(([key, value]) => (
        <div
          key={key}
          className="flex justify-between border-b border-gray-700/50 last:border-b-0 py-1.5"
        >
          <dt className="text-sm text-gray-300">{key}:</dt>
          <dd
            className={`text-sm font-mono ${typeof value === "number" && value < 0
              ? "text-red-400"
              : "text-green-300"
              }`}
          >
            {formatValue(key, value)}
          </dd>
        </div>
      ))}
    </dl>
  );

  return (
    <div className="space-y-8">
      <h2 className="text-3xl font-extrabold text-indigo-400 border-b border-gray-700 pb-4">
        Fundamental Overview: {ticker}
      </h2>
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        <StyledCard title="Key Financial Ratios & Growth" icon={Percent}>
          {renderKeyValues(allRatios)}
        </StyledCard>
        <StyledCard title="Valuation & Market Data" icon={DollarSign}>
          {renderKeyValues(otherFundamentals)}
        </StyledCard>
        <StyledCard title="Balance Sheet Snapshot" icon={BookOpen}>
          {renderKeyValues(balanceSheetMetrics)}
        </StyledCard>
      </div>
      <StyledCard title="Annual Revenue Trend" icon={BarChart2}>
        <Chart title="" data={revenueChartData} type="bar" />
      </StyledCard>
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {renderDataTable(
          "Income Statement (Annual)",
          normalizedIncomeStatement,
          FileText
        )}
        {renderDataTable(
          "Balance Sheet (Annual)",
          normalizedBalanceSheet,
          BookOpen
        )}
        <div className="lg:col-span-2">
          {renderDataTable(
            "Cash Flow Statement (Annual)",
            normalizedCashFlow,
            Hash
          )}
        </div>
      </div>
    </div>
  );
};
// --- 🌟 END: FIXED FinancialAnalysisContent Component ---

// --- 🌟 START: FIXED MarketNewsContent Component ---
const MarketNewsContent = ({ ticker }) => {
  const [newsData, setNewsData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    const fetchNews = async () => {
      setLoading(true);
      setError(null);
      setNewsData(null);
      try {
        const response = await fetch(`http://127.0.0.1:8000/api/stocks/${ticker}/market-news/`);
        console.log(response)
        if (!response.ok) {
          console.log(error)
          throw new Error(`Failed to fetch news (Status: ${response.status})`);
        }
        const data = await response.json();
        setNewsData(data);
      } catch (err) {
        setError(err.message);
      } finally {
        setLoading(false);
      }
    };
    fetchNews();
  }, [ticker]);

  if (loading) {
    return (
      <div className="flex items-center justify-center h-96">
        <RefreshCcw className="animate-spin w-8 h-8 mr-3 text-indigo-400" />
        <span className="text-xl text-gray-300">Fetching Market News...</span>
      </div>
    );
  }
  if (error) {
    return (
      <StyledCard title="Error" icon={Activity}>
        <div className="text-center text-red-400">
          <p className="text-lg font-semibold">Could not load news data.</p>
          <p className="font-mono bg-gray-900 p-2 rounded">{error}</p>
        </div>
      </StyledCard>
    );
  }
  if (!newsData || !newsData.sentiment) {
    return (
      <StyledCard title="Market News" icon={Newspaper}>
        <p className="text-gray-400">No news or sentiment data found.</p>
      </StyledCard>
    );
  }

  // --- ✅ FIXED: Keys mapped to your market_news.py service ---
  const { sentiment, articles } = newsData;
  const sentimentLabel = sentiment.overall_sentiment || "NEUTRAL";
  const sentimentEmoji =
    sentimentLabel === "POSITIVE"
      ? "🟢"
      : sentimentLabel === "NEGATIVE"
        ? "🔴"
        : "🟡";

  return (
    <div className="space-y-8">
      <StyledCard title="Latest Market News & Sentiment" icon={Newspaper}>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-6">
          <div className="text-center">
            <div className="text-sm text-gray-400 mb-1">Overall Sentiment</div>
            <div className="text-3xl font-bold">
              {sentimentEmoji} {sentimentLabel}
            </div>
          </div>
          <div className="text-center">
            <div className="text-sm text-gray-400 mb-1">Confidence</div>
            <div className="text-3xl font-bold">
              {(sentiment.confidence || 0).toFixed(1)}%
            </div>
          </div>
          <div className="text-center">
            {/* Your service uses 'articles_analyzed' not 'article_count' */}
            <div className="text-sm text-gray-400 mb-1">Articles Analyzed</div>
            <div className="text-3xl font-bold">
              {sentiment.articles_analyzed || 0}
            </div>
          </div>
        </div>
        <div className="bg-gray-900/50 p-4 rounded-lg text-gray-300">
          <p>{sentiment.summary || "No sentiment summary available."}</p>
        </div>
      </StyledCard>
      <StyledCard
        title={`Latest News Articles (${articles?.length || 0} found)`}
        icon={FileText}
      >
        <div className="space-y-4">
          {articles && articles.length > 0 ? (
            articles.map((article, idx) => (
              <details
                key={idx}
                className="bg-gray-900/50 p-4 rounded-lg group"
              >
                <summary className="cursor-pointer font-semibold text-indigo-300 group-open:mb-3">
                  {article.title || "No Title"}
                </summary>
                <div className="space-y-2 text-sm">
                  <p className="text-gray-400">
                    <strong>Published:</strong>{" "}
                    {article.published_date || "N/A"} | <strong>Source:</strong>{" "}
                    {article.source || "N/A"}
                  </p>
                  <p className="text-gray-300">
                    {article.content || "No content summary."}
                  </p>
                  <a
                    href={article.url}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="text-blue-400 hover:underline"
                  >
                    Read Full Article &rarr;
                  </a>
                </div>
              </details>
            ))
          ) : (
            <p className="text-gray-400">No articles found.</p>
          )}
        </div>
      </StyledCard>
    </div>
  );
};
// --- 🌟 END: FIXED MarketNewsContent Component ---

// --- 🌟 START: InstitutionalAnalysisContent Component ---
// const InstitutionalAnalysisContent = ({ ticker }) => {
//   const [institutionalData, setInstitutionalData] = useState(null);
//   const [loading, setLoading] = useState(true);
//   const [error, setError] = useState(null);
//   const [analysisRunning, setAnalysisRunning] = useState(false);

//   // Demo data function - ADD THIS
//   const getDemoInstitutionalData = (ticker) => {
//     return {
//       "ticker": ticker,
//       "final_decision": {
//         "action": "BUY",
//         "confidence": 73.3,
//         "reasoning": "Tech: BUY | Sentiment: SELL | Inst: STRONG BUY | Risk: LOW"
//       },
//       "scores": {
//         "institutional": 76.2,
//         "technical": 68,
//         "risk": "LOW", 
//         "sentiment": "NEUTRAL"
//       },
//       "agents": {
//         "fii_momentum": {
//           "fii_today": 500.0,
//           "fii_30_day_avg": 200.0,
//           "ratio": 2.5,
//           "signal": "BULLISH"
//         },
//         "lofs_strategy": {
//           "current_price": 2990.2,
//           "ma_20": 3021.0,
//           "signal": "SELL"
//         },
//         "smart_money": {
//           "previous": 5.0,
//           "current": 7.0,
//           "change": 2.0,
//           "signal": "BUYING"
//         },
//         "accumulation": {
//           "support": 2943.1,
//           "distance_pct": 1.58
//         },
//         "distribution": {
//           "resistance": 3098.0,
//           "distance_pct": 3.61
//         },
//         "breakout": {
//           "volume_ratio": 0.83,
//           "signal": "NORMAL"
//         },
//         "ifi": {
//           "volume_ratio": 0.83,
//           "price_change_pct": -2.2,
//           "ifi_value": 0.92
//         }
//       }
//     };
//   };

//   // Simple version that always uses demo data
//   const runInstitutionalAnalysis = async () => {
//     setAnalysisRunning(true);
//     setError(null);

//     // Simulate API call delay
//     await new Promise(resolve => setTimeout(resolve, 1000));

//     // Always use demo data for now
//     const demoData = getDemoInstitutionalData(ticker);
//     setInstitutionalData(demoData);

//     setAnalysisRunning(false);
//     setLoading(false);
//   };

//   useEffect(() => {
//     runInstitutionalAnalysis();
//   }, [ticker]);

//   const getSignalColor = (signal) => {
//     switch (signal?.toUpperCase()) {
//       case "BULLISH":
//       case "BUY":
//       case "BUYING":
//       case "STRONG BUY":
//         return "text-green-400";
//       case "BEARISH":
//       case "SELL":
//       case "SELLING":
//         return "text-red-400";
//       default:
//         return "text-yellow-400";
//     }
//   };

//   const getSignalIcon = (signal) => {
//     switch (signal?.toUpperCase()) {
//       case "BULLISH":
//       case "BUY":
//       case "BUYING":
//       case "STRONG BUY":
//         return <TrendingUp className="w-4 h-4 text-green-400" />;
//       case "BEARISH":
//       case "SELL":
//       case "SELLING":
//         return <TrendingDown className="w-4 h-4 text-red-400" />;
//       default:
//         return <Minus className="w-4 h-4 text-yellow-400" />;
//     }
//   };

//   const getRiskColor = (risk) => {
//     switch (risk?.toUpperCase()) {
//       case "LOW":
//         return "text-green-400";
//       case "MEDIUM":
//         return "text-yellow-400";
//       case "HIGH":
//         return "text-red-400";
//       default:
//         return "text-gray-400";
//     }
//   };

//   if (loading || analysisRunning) {
//     return (
//       <div className="flex flex-col items-center justify-center h-96">
//         <RefreshCcw className="animate-spin w-8 h-8 mr-3 text-indigo-400" />
//         <span className="text-xl text-gray-300 mt-4">
//           {analysisRunning ? "Running Institutional Analysis..." : "Loading..."}
//         </span>
//       </div>
//     );
//   }

//   if (error) {
//     return (
//       <StyledCard title="Error" icon={AlertCircle}>
//         <div className="text-center text-red-400">
//           <p className="text-lg font-semibold">Could not load institutional analysis.</p>
//           <p className="font-mono bg-gray-900 p-2 rounded mt-2">{error}</p>
//           <button
//             onClick={runInstitutionalAnalysis}
//             className="mt-4 bg-indigo-600 hover:bg-indigo-700 text-white px-4 py-2 rounded-lg transition duration-150"
//           >
//             Retry Analysis
//           </button>
//         </div>
//       </StyledCard>
//     );
//   }

//   if (!institutionalData) {
//     return (
//       <div className="text-center py-10">
//         <p className="text-gray-400 mb-4">No institutional data available</p>
//         <button
//           onClick={runInstitutionalAnalysis}
//           className="bg-indigo-600 hover:bg-indigo-700 text-white px-6 py-3 rounded-lg transition duration-150"
//         >
//           Run Institutional Analysis
//         </button>
//       </div>
//     );
//   }

//   const { final_decision, scores, agents } = institutionalData;

//   return (
//     <div className="space-y-8">
//       {/* Header */}




//       {/* Analysis Complete Section */}
//       <StyledCard title="Analysis Complete" icon={Target}>
//         <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
//           <div className="text-center">
//             <div className="text-sm text-gray-400 mb-2">Final Decision</div>
//             <div className={`text-2xl font-bold ${getSignalColor(final_decision?.action)}`}>
//               {final_decision?.action || "N/A"}
//             </div>
//             <div className="text-sm text-gray-300 mt-1">Institutional Score</div>
//           </div>

//           <div className="text-center">
//             <div className="text-sm text-gray-400 mb-2">Technical Score</div>
//             <div className="text-2xl font-bold text-white">{scores?.technical || "N/A"}/100</div>
//             <div className={`text-sm ${getRiskColor(scores?.risk)}`}>
//               Risk Level: {scores?.risk || "N/A"}
//             </div>
//           </div>

//           <div className="text-center">
//             <div className="text-sm text-gray-400 mb-2">Confidence</div>
//             <div className="text-2xl font-bold text-green-400">
//               {final_decision?.confidence ? `${final_decision.confidence}%` : "N/A"}
//             </div>
//             <div className="text-sm text-gray-300 mt-1">Accuracy</div>
//           </div>

//           <div className="text-center">
//             <div className="text-sm text-gray-400 mb-2">Sentiment</div>
//             <div className={`text-2xl font-bold ${getSignalColor(scores?.sentiment)}`}>
//               {scores?.sentiment || "N/A"}
//             </div>
//             <div className="text-sm text-gray-300 mt-1">Market Sentiment</div>
//           </div>
//         </div>

//         {/* Reasoning */}
//         {final_decision?.reasoning && (
//           <div className="mt-6 p-4 bg-gray-900/50 rounded-lg">
//             <div className="text-sm text-gray-400 mb-2">Decision Reasoning:</div>
//             <div className="text-white font-mono text-sm">{final_decision.reasoning}</div>
//           </div>
//         )}
//       </StyledCard>

//       {/* What Each Agent is Doing */}
//       <StyledCard title="What Each of the 13 Agents is Doing" icon={Users}>
//         <p className="text-gray-400 mb-6">See exactly what each agent analyzed and its recommendation</p>

//         <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-6">
//           <div className="text-center p-4 bg-gray-900/50 rounded-lg">
//             <div className="text-lg font-semibold text-indigo-400">Research Agents (1-3)</div>
//           </div>
//           <div className="text-center p-4 bg-gray-900/50 rounded-lg">
//             <div className="text-lg font-semibold text-indigo-400">Detection Agents (6-12)</div>
//           </div>
//           <div className="text-center p-4 bg-gray-900/50 rounded-lg">
//             <div className="text-lg font-semibold text-indigo-400">Summary</div>
//           </div>
//         </div>

//         {/* Research-Backed Agents Section */}
//         <div className="mb-8">
//           <h3 className="text-xl font-semibold text-white mb-4 border-b border-gray-700 pb-2">
//             Research-Backed Agents (Based on Academic Papers)
//           </h3>
//           <p className="text-gray-400 mb-6">These 5 agents use strategies from published financial research</p>

//           {/* Agent 1: FII Momentum Detector */}
//           <div className="mb-6 p-4 bg-gray-900/30 rounded-lg">
//             <div className="flex items-center gap-2 mb-3">
//               {getSignalIcon(agents?.fii_momentum?.signal)}
//               <h4 className="text-lg font-semibold text-white">Agent 1: FII Momentum Detector</h4>
//             </div>
//             <p className="text-gray-300 mb-3"><strong>What it does:</strong> Tracks Foreign Institutional Investor money flows</p>

//             <div className="mb-3">
//               <strong className="text-gray-400">Inputs (Data It uses):</strong>
//               <ul className="list-disc list-inside text-gray-300 ml-4 mt-1">
//                 <li>FII Today: ${agents?.fii_momentum?.fii_today || "N/A"} Cr</li>
//                 <li>Ratio: {agents?.fii_momentum?.ratio || "N/A"}</li>
//                 <li>FII 30-Day Avg: ${agents?.fii_momentum?.fii_30_day_avg || "N/A"} Cr</li>
//               </ul>
//             </div>

//             <div className="mb-3">
//               <strong className="text-gray-400">Logic:</strong>
//               <ul className="list-disc list-inside text-gray-300 ml-4 mt-1">
//                 <li>If Ratio &gt; 2.0 → BULLISH (strong buying)</li>
//                 <li>Else If Ratio &lt; 0.5 → BEARISH (selling)</li>
//                 <li>Else → NEUTRAL</li>
//               </ul>
//             </div>

//             <div>
//               <strong className="text-gray-400">Output:</strong>
//               <div className={`mt-1 ${getSignalColor(agents?.fii_momentum?.signal)}`}>
//                 {agents?.fii_momentum?.signal || "N/A"} - FII ratio {agents?.fii_momentum?.ratio || "N/A"}x shows {
//                   agents?.fii_momentum?.ratio > 2 ? "strong foreign buying" : 
//                   agents?.fii_momentum?.ratio < 0.5 ? "foreign selling" : "neutral foreign activity"
//                 }
//               </div>
//             </div>
//           </div>

//           {/* Agent 2: Execution Breakdown Detector */}
//           <div className="mb-6 p-4 bg-gray-900/30 rounded-lg">
//             <div className="flex items-center gap-2 mb-3">
//               <Minus className="w-4 h-4 text-yellow-400" />
//               <h4 className="text-lg font-semibold text-white">Agent 2: Execution Breakdown Detector</h4>
//             </div>
//             <p className="text-gray-300 mb-3"><strong>What it does:</strong> Detects when institutions split large orders into pieces</p>
//             <p className="text-gray-300 mb-3"><strong>Inputs:</strong> NSE order flow patterns (real-time)</p>
//             <p className="text-gray-300 mb-3"><strong>Logic:</strong> If 20+ small orders at same price → institution hiding order</p>
//             <p className="text-yellow-400"><strong>Output:</strong> Requires real-time NSE data (not available in demo)</p>
//           </div>

//           {/* Agent 3: Volume Pattern Recognition */}
//           <div className="mb-6 p-4 bg-gray-900/30 rounded-lg">
//             <div className="flex items-center gap-2 mb-3">
//               {getSignalIcon(agents?.breakout?.signal === "NORMAL" ? "NEUTRAL" : agents?.breakout?.signal)}
//               <h4 className="text-lg font-semibold text-white">Agent 3: Volume Pattern Recognition</h4>
//             </div>
//             <p className="text-gray-300 mb-3"><strong>What it does:</strong> Analyzes volume trends to detect institutional activity</p>

//             <div className="mb-3">
//               <strong className="text-gray-400">Inputs:</strong>
//               <ul className="list-disc list-inside text-gray-300 ml-4 mt-1">
//                 <li>Volume Ratio: {agents?.breakout?.volume_ratio || "N/A"}</li>
//                 <li>Price Change: {agents?.ifi?.price_change_pct || "N/A"}%</li>
//               </ul>
//             </div>

//             <p className="text-gray-300 mb-3"><strong>Logic:</strong> Rising volume + rising price = Accumulation</p>
//             <div className={getSignalColor(agents?.breakout?.signal === "NORMAL" ? "NEUTRAL" : agents?.breakout?.signal)}>
//               <strong>Output:</strong> {agents?.breakout?.signal || "NEUTRAL"} - Volume ratio {agents?.breakout?.volume_ratio || "N/A"}
//             </div>
//           </div>

//           {/* Agent 4: LOFS Strategy */}
//           <div className="mb-6 p-4 bg-gray-900/30 rounded-lg">
//             <div className="flex items-center gap-2 mb-3">
//               {getSignalIcon(agents?.lofs_strategy?.signal)}
//               <h4 className="text-lg font-semibold text-white">Agent 4: LOFS Strategy (Long Only Filter)</h4>
//             </div>
//             <p className="text-gray-300 mb-3"><strong>What it does:</strong> Simple: Buy when price &gt; 20-day average</p>

//             <div className="mb-3">
//               <strong className="text-gray-400">Inputs:</strong>
//               <ul className="list-disc list-inside text-gray-300 ml-4 mt-1">
//                 <li>Current Price: ${agents?.lofs_strategy?.current_price || "N/A"}</li>
//                 <li>20-Day Moving Average: ${agents?.lofs_strategy?.ma_20 || "N/A"}</li>
//               </ul>
//             </div>

//             <p className="text-gray-300 mb-3"><strong>Logic:</strong> Price above average = Uptrend = BUY</p>
//             <div className={getSignalColor(agents?.lofs_strategy?.signal)}>
//               <strong>Output:</strong> {agents?.lofs_strategy?.signal || "N/A"} - Price ${agents?.lofs_strategy?.current_price || "N/A"} is {
//                 agents?.lofs_strategy?.current_price > agents?.lofs_strategy?.ma_20 ? "above" : "below"
//               } MA ${agents?.lofs_strategy?.ma_20 || "N/A"}
//             </div>
//           </div>

//           {/* Agent 5: Master Institutional Aggregator */}
//           <div className="p-4 bg-gray-900/30 rounded-lg">
//             <div className="flex items-center gap-2 mb-3">
//               <Activity className="w-4 h-4 text-indigo-400" />
//               <h4 className="text-lg font-semibold text-white">Agent 5: Master Institutional Aggregator</h4>
//             </div>
//             <p className="text-gray-300 mb-3"><strong>What it does:</strong> Combines all 12 other agents into ONE final score</p>
//             <p className="text-gray-300 mb-3"><strong>Inputs:</strong> Scores from Agents 1-4 + 6-13</p>
//             <p className="text-gray-300 mb-3"><strong>Logic:</strong> Average all agent scores</p>
//             <div className="text-white">
//               <strong>Output:</strong> Final Institutional Score: {scores?.institutional || "N/A"}/100
//             </div>
//           </div>
//         </div>
//       </StyledCard>
//     </div>
//   );
// };
// --- 🌟 START: InstitutionalAnalysisContent Component (ENHANCED UI) ---
const InstitutionalAnalysisContent = ({ ticker }) => {
  const [instData, setInstData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    const fetchInstitutional = async () => {
      try {
        setLoading(true);
        setError(null);

        const res = await fetch(
          `http://127.0.0.1:8000/api/stocks/${encodeURIComponent(
            ticker
          )}/agent/institutional/`
        );

        if (!res.ok) {
          let msg = `Failed to fetch institutional agent data (Status: ${res.status})`;
          try {
            const j = await res.json();
            if (j?.error) msg = j.error;
          } catch {}
          throw new Error(msg);
        }

        const json = await res.json();
        setInstData(json);
      } catch (err) {
        setError(err.message || "Error fetching institutional data");
      } finally {
        setLoading(false);
      }
    };

    fetchInstitutional();
  }, [ticker]);

  const actionColor = (action) => {
    if (!action) return "text-gray-300";
    const a = action.toUpperCase();
    if (a.includes("BUY")) return "text-green-400";
    if (a.includes("SELL") || a.includes("DOWN"))
      return "text-red-400";
    if (a.includes("BREAKOUT")) return "text-yellow-400";
    return "text-gray-300";
  };

  const badgeColor = (action) => {
    if (!action) return "bg-gray-600 text-gray-200";
    const a = action.toUpperCase();
    if (a.includes("BUY"))
      return "bg-gradient-to-r from-green-500/30 to-emerald-500/20 text-green-300 border border-green-400/50 shadow-lg shadow-green-500/10";
    if (a.includes("SELL") || a.includes("DOWN"))
      return "bg-gradient-to-r from-red-500/30 to-rose-500/20 text-red-300 border border-red-400/50 shadow-lg shadow-red-500/10";
    if (a.includes("BREAKOUT"))
      return "bg-gradient-to-r from-yellow-500/30 to-amber-500/20 text-yellow-300 border border-yellow-400/50 shadow-lg shadow-yellow-500/10";
    return "bg-gradient-to-r from-gray-600/30 to-gray-500/20 text-gray-300 border border-gray-500/40";
  };

  const scoreColor = (s) => {
    if (typeof s !== "number") return "text-gray-300";
    if (s > 0) return "text-green-300";
    if (s < 0) return "text-red-300";
    return "text-gray-300";
  };

  const scoreGradient = (s) => {
    if (typeof s !== "number") return "from-gray-600 to-gray-500";
    if (s > 0) return "from-green-600 to-emerald-500";
    if (s < 0) return "from-red-600 to-rose-500";
    return "from-gray-600 to-gray-500";
  };

  const pretty = (k) =>
    k.replace(/_/g, " ").replace(/\b\w/g, (c) => c.toUpperCase());

  if (loading) {
    return (
      <div 
        className="flex items-center justify-center h-96"
        style={{
          background: "linear-gradient(135deg, #0f172a 0%, #1e293b 100%)"
        }}
      >
        <div className="text-center">
          <div className="relative">
            <RefreshCcw 
              className="animate-spin w-12 h-12 mx-auto mb-4 text-indigo-400"
              style={{ filter: "drop-shadow(0 0 8px rgba(99, 102, 241, 0.5))" }}
            />
            <div 
              className="absolute inset-0 w-12 h-12 mx-auto rounded-full animate-pulse"
              style={{
                background: "radial-gradient(circle, rgba(99, 102, 241, 0.3) 0%, transparent 70%)"
              }}
            />
          </div>
          <span 
            className="text-xl font-semibold bg-gradient-to-r from-indigo-300 to-purple-300 bg-clip-text text-transparent"
            style={{ textShadow: "0 2px 4px rgba(0,0,0,0.3)" }}
          >
            Analyzing Institutional Data...
          </span>
          <p className="text-gray-400 mt-2 text-sm">Processing 9 institutional agents</p>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div 
        className="rounded-2xl p-6 border backdrop-blur-sm"
        style={{
          background: "linear-gradient(135deg, rgba(239, 68, 68, 0.1) 0%, rgba(185, 28, 28, 0.05) 100%)",
          border: "1px solid rgba(239, 68, 68, 0.3)",
          boxShadow: "0 8px 32px rgba(239, 68, 68, 0.1)"
        }}
      >
        <div className="flex items-center mb-4">
          <AlertCircle className="w-8 h-8 text-red-400 mr-3" />
          <h3 
            className="text-2xl font-bold bg-gradient-to-r from-red-300 to-rose-300 bg-clip-text text-transparent"
          >
            Institutional Agent Error
          </h3>
        </div>
        <p 
          className="text-red-300 text-center p-4 rounded-xl"
          style={{
            background: "rgba(239, 68, 68, 0.1)",
            border: "1px solid rgba(239, 68, 68, 0.2)",
            backdropFilter: "blur(10px)"
          }}
        >
          {error}
        </p>
      </div>
    );
  }

  if (!instData || !instData.final_recommendation || !instData.agents) {
    return (
      <div 
        className="rounded-2xl p-6 border backdrop-blur-sm"
        style={{
          background: "linear-gradient(135deg, rgba(99, 102, 241, 0.1) 0%, rgba(139, 92, 246, 0.05) 100%)",
          border: "1px solid rgba(99, 102, 241, 0.3)",
          boxShadow: "0 8px 32px rgba(99, 102, 241, 0.1)"
        }}
      >
        <div className="flex items-center mb-4">
          <Users className="w-8 h-8 text-indigo-400 mr-3" />
          <h3 className="text-2xl font-bold text-indigo-300">Institutional Agents</h3>
        </div>
        <p className="text-gray-400 text-center py-8">No institutional agent data available.</p>
      </div>
    );
  }

  const { final_recommendation: fin, agents } = instData;

  return (
    <div className="space-y-8">
      {/* Enhanced Header */}
      <div className="text-center py-6 rounded-2xl" style={{
        background: "linear-gradient(135deg, rgba(30, 41, 59, 0.8) 0%, rgba(15, 23, 42, 0.9) 100%)",
        border: "1px solid rgba(99, 102, 241, 0.2)",
        boxShadow: "0 4px 20px rgba(0, 0, 0, 0.3)",
        position: "relative",
        overflow: "hidden"
      }}>
        <div 
          className="absolute inset-0 opacity-10"
          style={{
            background: "radial-gradient(circle at 30% 20%, rgba(99, 102, 241, 0.4) 0%, transparent 50%), radial-gradient(circle at 70% 80%, rgba(139, 92, 246, 0.3) 0%, transparent 50%)"
          }}
        />
        <h2 
          className="text-4xl font-extrabold bg-gradient-to-r from-indigo-300 via-purple-300 to-indigo-300 bg-clip-text text-transparent relative z-10 mb-2"
          style={{ textShadow: "0 4px 8px rgba(0,0,0,0.3)" }}
        >
          Institutional Multi-Agent System
        </h2>
        <p 
          className="text-xl text-gray-300 relative z-10"
          style={{ textShadow: "0 2px 4px rgba(0,0,0,0.3)" }}
        >
          {instData.ticker || ticker}
        </p>
      </div>

      {/* Enhanced Final Recommendation Card */}
      <div 
        className="rounded-2xl p-6 border backdrop-blur-sm"
        style={{
          background: "linear-gradient(135deg, rgba(30, 41, 59, 0.9) 0%, rgba(15, 23, 42, 0.95) 100%)",
          border: "1px solid rgba(99, 102, 241, 0.3)",
          boxShadow: "0 8px 32px rgba(99, 102, 241, 0.15)"
        }}
      >
        <div className="flex items-center mb-6">
          <Building className="w-8 h-8 text-indigo-400 mr-3" />
          <h3 className="text-2xl font-bold text-indigo-300">Master Institutional Recommendation</h3>
        </div>
        
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-6">
          <div 
            className="text-center p-4 rounded-xl backdrop-blur-sm"
            style={{
              background: "rgba(30, 41, 59, 0.6)",
              border: "1px solid rgba(99, 102, 241, 0.2)",
              boxShadow: "0 4px 16px rgba(0, 0, 0, 0.2)"
            }}
          >
            <p className="text-sm text-gray-400 mb-2">Final Signal</p>
            <span
              className={`px-6 py-3 rounded-full font-bold text-lg inline-block transition-all duration-300 hover:scale-105 ${badgeColor(
                fin.recommendation
              )}`}
              style={{ 
                backdropFilter: "blur(10px)",
                textShadow: "0 2px 4px rgba(0,0,0,0.3)"
              }}
            >
              {fin.recommendation}
            </span>
          </div>

          <div 
            className="text-center p-4 rounded-xl backdrop-blur-sm"
            style={{
              background: "rgba(30, 41, 59, 0.6)",
              border: "1px solid rgba(99, 102, 241, 0.2)",
              boxShadow: "0 4px 16px rgba(0, 0, 0, 0.2)"
            }}
          >
            <p className="text-sm text-gray-400 mb-2">Score</p>
            <div className="relative inline-block">
              <span 
                className={`text-4xl font-bold ${scoreColor(fin.score)} relative z-10`}
                style={{ textShadow: "0 2px 8px rgba(0,0,0,0.5)" }}
              >
                {fin.score?.toFixed(1)}
              </span>
              <div 
                className="absolute inset-0 rounded-full blur-md opacity-50"
                style={{ 
                  background: `linear-gradient(135deg, ${scoreColor(fin.score).replace('text-', '')} 0%, transparent 70%)` 
                }}
              />
            </div>
          </div>

          <div 
            className="text-center p-4 rounded-xl backdrop-blur-sm"
            style={{
              background: "rgba(30, 41, 59, 0.6)",
              border: "1px solid rgba(99, 102, 241, 0.2)",
              boxShadow: "0 4px 16px rgba(0, 0, 0, 0.2)"
            }}
          >
            <p className="text-sm text-gray-400 mb-2">Confidence</p>
            <div className="relative">
              <span 
                className="text-4xl font-bold text-indigo-300 relative z-10"
                style={{ textShadow: "0 2px 8px rgba(99, 102, 241, 0.5)" }}
              >
                {fin.confidence?.toFixed(1)}%
              </span>
              <div 
                className="absolute inset-0 rounded-full blur-md opacity-40"
                style={{ 
                  background: "linear-gradient(135deg, rgba(99, 102, 241, 0.6) 0%, transparent 70%)" 
                }}
              />
            </div>
          </div>
        </div>

        <div 
          className="p-5 rounded-xl backdrop-blur-sm transition-all duration-300 hover:border-indigo-400/30"
          style={{
            background: "linear-gradient(135deg, rgba(15, 23, 42, 0.8) 0%, rgba(30, 41, 59, 0.6) 100%)",
            border: "1px solid rgba(99, 102, 241, 0.2)",
            boxShadow: "0 4px 20px rgba(0, 0, 0, 0.2)"
          }}
        >
          <strong className="text-indigo-300 text-lg">Reasoning:</strong> 
          <p className="text-gray-200 text-base mt-2 leading-relaxed">{fin.reasoning}</p>
        </div>
      </div>

      {/* Enhanced Agent Breakdown */}
      <div 
        className="rounded-2xl p-6 border backdrop-blur-sm"
        style={{
          background: "linear-gradient(135deg, rgba(30, 41, 59, 0.9) 0%, rgba(15, 23, 42, 0.95) 100%)",
          border: "1px solid rgba(99, 102, 241, 0.3)",
          boxShadow: "0 8px 32px rgba(99, 102, 241, 0.15)"
        }}
      >
        <div className="flex items-center mb-6">
          <Users className="w-8 h-8 text-indigo-400 mr-3" />
          <h3 className="text-2xl font-bold text-indigo-300">Agent Breakdown</h3>
          <span 
            className="ml-4 px-3 py-1 text-sm rounded-full font-semibold"
            style={{
              background: "linear-gradient(135deg, rgba(99, 102, 241, 0.2) 0%, rgba(139, 92, 246, 0.1) 100%)",
              border: "1px solid rgba(99, 102, 241, 0.3)",
              color: "#a5b4fc"
            }}
          >
            9 Institutional Agents
          </span>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-6">
          {Object.entries(agents).map(([key, agent]) => (
            <div
              key={key}
              className="rounded-xl p-5 transition-all duration-300 hover:scale-[1.02] hover:shadow-2xl backdrop-blur-sm"
              style={{
                background: "linear-gradient(135deg, rgba(30, 41, 59, 0.7) 0%, rgba(15, 23, 42, 0.8) 100%)",
                border: "1px solid rgba(99, 102, 241, 0.2)",
                boxShadow: "0 4px 20px rgba(0, 0, 0, 0.2)"
              }}
            >
              <div className="flex justify-between items-center mb-4">
                <h3 
                  className="text-lg font-semibold bg-gradient-to-r from-indigo-300 to-purple-300 bg-clip-text text-transparent"
                  style={{ textShadow: "0 2px 4px rgba(0,0,0,0.3)" }}
                >
                  {pretty(key)}
                </h3>
                <span
                  className={`px-3 py-1 text-xs rounded-full font-bold transition-all duration-300 ${badgeColor(
                    agent.action
                  )}`}
                  style={{ textShadow: "0 1px 2px rgba(0,0,0,0.3)" }}
                >
                  {agent.action}
                </span>
              </div>

              <div className="grid grid-cols-3 text-sm gap-4 mb-4">
                <div 
                  className="text-center p-2 rounded-lg backdrop-blur-sm"
                  style={{
                    background: "rgba(15, 23, 42, 0.5)",
                    border: "1px solid rgba(99, 102, 241, 0.1)"
                  }}
                >
                  <p className="text-gray-400 text-xs mb-1">Score</p>
                  <p 
                    className={`font-mono font-bold ${scoreColor(agent.score)}`}
                    style={{ textShadow: "0 1px 3px rgba(0,0,0,0.4)" }}
                  >
                    {agent.score?.toFixed(1) || "N/A"}
                  </p>
                </div>
                <div 
                  className="text-center p-2 rounded-lg backdrop-blur-sm"
                  style={{
                    background: "rgba(15, 23, 42, 0.5)",
                    border: "1px solid rgba(99, 102, 241, 0.1)"
                  }}
                >
                  <p className="text-gray-400 text-xs mb-1">Conf.</p>
                  <p 
                    className="font-mono font-bold text-indigo-300"
                    style={{ textShadow: "0 1px 3px rgba(99, 102, 241, 0.3)" }}
                  >
                    {(agent.confidence ?? 0).toFixed(1)}%
                  </p>
                </div>
                <div 
                  className="text-center p-2 rounded-lg backdrop-blur-sm"
                  style={{
                    background: "rgba(15, 23, 42, 0.5)",
                    border: "1px solid rgba(99, 102, 241, 0.1)"
                  }}
                >
                  <p className="text-gray-400 text-xs mb-1">Time</p>
                  <p className="text-[0.65rem] text-gray-400 font-mono">
                    {agent.timestamp || "N/A"}
                  </p>
                </div>
              </div>

              <p 
                className="text-gray-200 text-sm mb-3 leading-relaxed p-3 rounded-lg"
                style={{
                  background: "rgba(15, 23, 42, 0.4)",
                  border: "1px solid rgba(99, 102, 241, 0.1)"
                }}
              >
                {agent.reason}
              </p>

              {agent.details && (
                <div 
                  className="mt-3 p-3 rounded-lg transition-all duration-300"
                  style={{
                    background: "linear-gradient(135deg, rgba(15, 23, 42, 0.6) 0%, rgba(30, 41, 59, 0.4) 100%)",
                    border: "1px solid rgba(99, 102, 241, 0.15)"
                  }}
                >
                  <p className="text-xs text-indigo-300 font-semibold mb-2">Analysis Details</p>
                  <dl className="text-xs space-y-2">
                    {Object.entries(agent.details).map(([k, v]) => (
                      <div
                        key={k}
                        className="flex justify-between items-center py-1 border-b border-gray-700/30 last:border-0"
                      >
                        <dt className="text-gray-400 flex-1">
                          {k.replace(/_/g, " ")}
                        </dt>
                        <dd 
                          className="font-mono text-gray-300 font-bold text-right flex-1"
                          style={{ textShadow: "0 1px 2px rgba(0,0,0,0.3)" }}
                        >
                          {typeof v === "number" ? v.toFixed(2) : String(v)}
                        </dd>
                      </div>
                    ))}
                  </dl>
                </div>
              )}
            </div>
          ))}
        </div>
      </div>
    </div>
  );
};
// --- 🌟 END: InstitutionalAnalysisContent Component ---

// --- 🌟 END: InstitutionalAnalysisContent Component ------ 🌟 END: InstitutionalAnalysisContent Component ---

// --- 🌟 START: FIXED ChartsAndDataContent Component ---
const ChartsAndDataContent = ({ data, renderGenericPlot, buildLine }) => {
  if (!data || !data.price_data) {
    return (
      <StyledCard title="Charts & Data" icon={ChartPie}>
        <p className="text-gray-400">
          No data available. This component requires data from the Technical
          Analysis fetch.
        </p>
      </StyledCard>
    );
  }

  const { price_data, rsi_data, macd_data } = data;

  // 1. Build Stochastic Plot
  const buildStochPlot = () => {
    const dates = price_data.dates || [];
    // These keys are NOT in your technical_analysis.py.
    // The chart will be empty until the backend developer adds them.
    const k_line = buildLine(
      dates,
      price_data.Stoch_K || [],
      "Stochastic %K",
      "#00b894" // Green
    );
    const d_line = buildLine(
      dates,
      price_data.Stoch_D || [],
      "Stochastic %D",
      "#ff7675" // Red
    );
    const layout = {
      title: "Stochastic Oscillator",
      template: "plotly_dark",
      height: 300,
      yaxis: { range: [0, 100] },
      shapes:
        dates.length > 0
          ? [
            {
              type: "line",
              x0: dates[0],
              y0: 80,
              x1: dates[dates.length - 1],
              y1: 80,
              line: { color: "red", dash: "dash" },
            },
            {
              type: "line",
              x0: dates[0],
              y0: 20,
              x1: dates[dates.length - 1],
              y1: 20,
              line: { color: "green", dash: "dash" },
            },
          ]
          : [],
    };
    return { data: [k_line, d_line], layout };
  };

  // 2. Build OBV Plot
  const buildObvPlot = () => {
    const dates = price_data.dates || [];
    // This key is also NOT in your technical_analysis.py.
    const obv_line = buildLine(
      dates,
      price_data.OBV || [], // This will be empty
      "On-Balance Volume",
      "#6c5ce7" // Purple
    );
    const layout = {
      title: "On-Balance Volume (OBV)",
      template: "plotly_dark",
      height: 300,
    };
    return { data: [obv_line], layout };
  };

  // 3. ✅ FIXED: Build Recent Data Table
  const buildRecentDataTable = () => {
    const headers = [
      "Date",
      "Open",
      "High",
      "Low",
      "Close",
      "Volume",
      "RSI",
      "MACD",
    ];
    const numRows = price_data.dates?.length || 0;
    if (numRows === 0) return <p>No recent data.</p>;

    // --- Create Lookup Maps for RSI and MACD ---
    const rsiMap = new Map();
    if (rsi_data && rsi_data.dates && rsi_data.values) {
      rsi_data.dates.forEach((date, i) => {
        rsiMap.set(date, rsi_data.values[i]);
      });
    }

    const macdMap = new Map();
    if (macd_data && macd_data.dates && macd_data.macd) {
      macd_data.dates.forEach((date, i) => {
        macdMap.set(date, macd_data.macd[i]);
      });
    }
    // --- End Lookup Maps ---

    const startIndex = Math.max(0, numRows - 20);
    const tableRows = [];
    for (let i = numRows - 1; i >= startIndex; i--) {
      const date = price_data.dates[i];
      tableRows.push({
        Date: date,
        Open: price_data.open[i],
        High: price_data.high[i],
        Low: price_data.low[i],
        Close: price_data.close[i],
        Volume: price_data.volume[i],
        RSI: rsiMap.get(date), // Look up RSI from the map
        MACD: macdMap.get(date), // Look up MACD from the map
      });
    }

    return (
      <div className="overflow-x-auto max-h-96">
        <table className="min-w-full divide-y divide-gray-700">
          <thead className="bg-gray-900/50 sticky top-0">
            <tr>
              {headers.map((header) => (
                <th
                  key={header}
                  className="px-4 py-3 text-left text-xs font-medium text-indigo-300 uppercase tracking-wider"
                >
                  {header}
                </th>
              ))}
            </tr>
          </thead>
          <tbody className="divide-y divide-gray-800">
            {tableRows.map((row) => (
              <tr
                key={row.Date}
                className="hover:bg-gray-700/50 transition duration-150"
              >
                {headers.map((header) => {
                  const value = row[header];
                  const key = header.toLowerCase();

                  let formattedValue = value;
                  if (typeof value === "number") {
                    if (key === "volume") {
                      formattedValue = value.toLocaleString();
                    } else if (key !== "date") {
                      formattedValue = value.toFixed(4);
                    }
                  } else if (value === null || typeof value === "undefined") {
                    formattedValue = "N/A";
                  }

                  return (
                    <td
                      key={header}
                      className="px-4 py-3 whitespace-nowrap text-sm text-gray-300 font-mono"
                    >
                      {formattedValue}
                    </td>
                  );
                })}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    );
  };

  return (
    <div className="space-y-8">
      <h2 className="text-3xl font-extrabold text-indigo-400 border-b border-gray-700 pb-4">
        Additional Charts & Data
      </h2>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* These will now render as empty charts, as requested */}
        {renderGenericPlot(buildStochPlot(), 300)}
        {renderGenericPlot(buildObvPlot(), 300)}
      </div>

      <StyledCard title="Recent Data (Last 20 Days)" icon={FileText}>
        {buildRecentDataTable()}
      </StyledCard>
    </div>
  );
};

// --- 🌟 FIXED: MultiAgentAnalysisContent Component (Matches Other Tabs) ---
const MultiAgentAnalysisContent = ({ ticker }) => {
  const [agentData, setAgentData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    const fetchAgentAnalysis = async () => {
      try {
        setLoading(true);
        setError(null);
        setAgentData(null); // Reset data on new fetch

        const response = await fetch(
          `http://127.0.0.1:8000/api/stocks/${ticker}/agent/technical/`
        );

        if (!response.ok) {
          throw new Error(`Failed to fetch multi-agent analysis (Status: ${response.status})`);
        }

        const data = await response.json();
        setAgentData(data);
      } catch (err) {
        setError(err.message);
      } finally {
        setLoading(false);
      }
    };

    fetchAgentAnalysis();
  }, [ticker]);

  // Rest of your component logic remains the same...
  const getActionColor = (action) => {
    if (!action) return "text-gray-300";
    const a = action.toUpperCase();
    if (a.includes("BUY")) return "text-green-400";
    if (a.includes("SELL")) return "text-red-400";
    if (a.includes("HOLD")) return "text-yellow-400";
    return "text-gray-300";
  };

  const getBadgeColor = (action) => {
    if (!action) return "bg-gray-600 text-gray-200";
    const a = action.toUpperCase();
    if (a.includes("BUY")) 
      return "bg-gradient-to-r from-green-500/30 to-emerald-500/20 text-green-300 border border-green-400/50 shadow-lg shadow-green-500/10";
    if (a.includes("SELL")) 
      return "bg-gradient-to-r from-red-500/30 to-rose-500/20 text-red-300 border border-red-400/50 shadow-lg shadow-red-500/10";
    if (a.includes("HOLD")) 
      return "bg-gradient-to-r from-yellow-500/30 to-amber-500/20 text-yellow-300 border border-yellow-400/50 shadow-lg shadow-yellow-500/10";
    return "bg-gradient-to-r from-gray-600/30 to-gray-500/20 text-gray-300 border border-gray-500/40";
  };

  const getConfidenceColor = (confidence) => {
    if (confidence >= 70) return "text-green-400";
    if (confidence >= 50) return "text-yellow-400";
    return "text-red-400";
  };

  const getSentimentColor = (sentiment) => {
    if (sentiment === "positive") return "text-green-400";
    if (sentiment === "negative") return "text-red-400";
    return "text-yellow-400";
  };

  const getRiskColor = (risk) => {
    if (risk === "LOW") return "text-green-400";
    if (risk === "MEDIUM") return "text-yellow-400";
    if (risk === "HIGH") return "text-red-400";
    return "text-gray-400";
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center h-96">
        <RefreshCcw className="animate-spin w-8 h-8 mr-3 text-indigo-400" />
        <span className="text-xl text-gray-300">Fetching Multi-Agent Analysis...</span>
      </div>
    );
  }

  if (error) {
    return (
      <StyledCard title="Error" icon={Activity}>
        <div className="text-center text-red-400">
          <p className="text-lg font-semibold">Could not load multi-agent analysis.</p>
          <p className="font-mono bg-gray-900 p-2 rounded">{error}</p>
        </div>
      </StyledCard>
    );
  }

  if (!agentData || !agentData.agents_output) {
    return (
      <StyledCard title="Multi-Agent Analysis" icon={Users}>
        <p className="text-gray-400">No multi-agent analysis data found.</p>
      </StyledCard>
    );
  }

  const { agents_output, current_price, timestamp } = agentData;
  const { master_agent, technical_agent, sentiment_agent, risk_agent, portfolio_agent, debate_agent } = agents_output;

  return (
    <div className="space-y-8">
      {/* Enhanced Header */}
      <div className="text-center py-6 rounded-2xl" style={{
        background: "linear-gradient(135deg, rgba(30, 41, 59, 0.8) 0%, rgba(15, 23, 42, 0.9) 100%)",
        border: "1px solid rgba(99, 102, 241, 0.2)",
        boxShadow: "0 4px 20px rgba(0, 0, 0, 0.3)",
        position: "relative",
        overflow: "hidden"
      }}>
        <div 
          className="absolute inset-0 opacity-10"
          style={{
            background: "radial-gradient(circle at 30% 20%, rgba(99, 102, 241, 0.4) 0%, transparent 50%), radial-gradient(circle at 70% 80%, rgba(139, 92, 246, 0.3) 0%, transparent 50%)"
          }}
        />
        <h2 
          className="text-4xl font-extrabold bg-gradient-to-r from-indigo-300 via-purple-300 to-indigo-300 bg-clip-text text-transparent relative z-10 mb-2"
          style={{ textShadow: "0 4px 8px rgba(0,0,0,0.3)" }}
        >
          AI Multi-Agent Trading System
        </h2>
        <p 
          className="text-xl text-gray-300 relative z-10"
          style={{ textShadow: "0 2px 4px rgba(0,0,0,0.3)" }}
        >
          {ticker} • ₹{current_price?.toFixed(2) || "N/A"}
        </p>
        <p className="text-sm text-gray-400 mt-2 relative z-10">
          Analysis Time: {new Date(timestamp).toLocaleString()}
        </p>
      </div>

      {/* Master Recommendation Card */}
      <div 
        className="rounded-2xl p-6 border backdrop-blur-sm"
        style={{
          background: "linear-gradient(135deg, rgba(30, 41, 59, 0.9) 0%, rgba(15, 23, 42, 0.95) 100%)",
          border: "1px solid rgba(99, 102, 241, 0.3)",
          boxShadow: "0 8px 32px rgba(99, 102, 241, 0.15)"
        }}
      >
        <div className="flex items-center mb-6">
          <Target className="w-8 h-8 text-indigo-400 mr-3" />
          <h3 className="text-2xl font-bold text-indigo-300">Master Agent Decision</h3>
        </div>
        
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-6">
          <div 
            className="text-center p-4 rounded-xl backdrop-blur-sm"
            style={{
              background: "rgba(30, 41, 59, 0.6)",
              border: "1px solid rgba(99, 102, 241, 0.2)",
              boxShadow: "0 4px 16px rgba(0, 0, 0, 0.2)"
            }}
          >
            <p className="text-sm text-gray-400 mb-2">Final Action</p>
            <span
              className={`px-6 py-3 rounded-full font-bold text-lg inline-block transition-all duration-300 hover:scale-105 ${getBadgeColor(
                master_agent?.final_action
              )}`}
              style={{ 
                backdropFilter: "blur(10px)",
                textShadow: "0 2px 4px rgba(0,0,0,0.3)"
              }}
            >
              {master_agent?.final_action || "N/A"}
            </span>
          </div>

          <div 
            className="text-center p-4 rounded-xl backdrop-blur-sm"
            style={{
              background: "rgba(30, 41, 59, 0.6)",
              border: "1px solid rgba(99, 102, 241, 0.2)",
              boxShadow: "0 4px 16px rgba(0, 0, 0, 0.2)"
            }}
          >
            <p className="text-sm text-gray-400 mb-2">Confidence</p>
            <div className="relative inline-block">
              <span 
                className={`text-4xl font-bold ${getConfidenceColor(master_agent?.confidence)} relative z-10`}
                style={{ textShadow: "0 2px 8px rgba(0,0,0,0.5)" }}
              >
                {master_agent?.confidence || 0}%
              </span>
              <div 
                className="absolute inset-0 rounded-full blur-md opacity-50"
                style={{ 
                  background: `linear-gradient(135deg, ${getConfidenceColor(master_agent?.confidence).replace('text-', '')} 0%, transparent 70%)` 
                }}
              />
            </div>
          </div>

          <div 
            className="text-center p-4 rounded-xl backdrop-blur-sm"
            style={{
              background: "rgba(30, 41, 59, 0.6)",
              border: "1px solid rgba(99, 102, 241, 0.2)",
              boxShadow: "0 4px 16px rgba(0, 0, 0, 0.2)"
            }}
          >
            <p className="text-sm text-gray-400 mb-2">Risk Level</p>
            <div className="relative">
              <span 
                className={`text-4xl font-bold ${getRiskColor(risk_agent?.risk_level)} relative z-10`}
                style={{ textShadow: "0 2px 8px rgba(0,0,0,0.5)" }}
              >
                {risk_agent?.risk_level || "N/A"}
              </span>
              <div 
                className="absolute inset-0 rounded-full blur-md opacity-40"
                style={{ 
                  background: `linear-gradient(135deg, ${getRiskColor(risk_agent?.risk_level).replace('text-', '')} 0%, transparent 70%)` 
                }}
              />
            </div>
          </div>
        </div>

        <div 
          className="p-5 rounded-xl backdrop-blur-sm transition-all duration-300 hover:border-indigo-400/30"
          style={{
            background: "linear-gradient(135deg, rgba(15, 23, 42, 0.8) 0%, rgba(30, 41, 59, 0.6) 100%)",
            border: "1px solid rgba(99, 102, 241, 0.2)",
            boxShadow: "0 4px 20px rgba(0, 0, 0, 0.2)"
          }}
        >
          <strong className="text-indigo-300 text-lg">Reasoning:</strong> 
          <p className="text-gray-200 text-base mt-2 leading-relaxed">
            {master_agent?.reasoning || "No reasoning provided."}
          </p>
        </div>
      </div>

      {/* Agent Breakdown */}
      <div 
        className="rounded-2xl p-6 border backdrop-blur-sm"
        style={{
          background: "linear-gradient(135deg, rgba(30, 41, 59, 0.9) 0%, rgba(15, 23, 42, 0.95) 100%)",
          border: "1px solid rgba(99, 102, 241, 0.3)",
          boxShadow: "0 8px 32px rgba(99, 102, 241, 0.15)"
        }}
      >
        <div className="flex items-center mb-6">
          <Users className="w-8 h-8 text-indigo-400 mr-3" />
          <h3 className="text-2xl font-bold text-indigo-300">Agent Breakdown</h3>
          <span 
            className="ml-4 px-3 py-1 text-sm rounded-full font-semibold"
            style={{
              background: "linear-gradient(135deg, rgba(99, 102, 241, 0.2) 0%, rgba(139, 92, 246, 0.1) 100%)",
              border: "1px solid rgba(99, 102, 241, 0.3)",
              color: "#a5b4fc"
            }}
          >
            5 Specialized Agents
          </span>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          {/* Technical Agent */}
          <div
            className="rounded-xl p-5 transition-all duration-300 hover:scale-[1.02] hover:shadow-2xl backdrop-blur-sm"
            style={{
              background: "linear-gradient(135deg, rgba(30, 41, 59, 0.7) 0%, rgba(15, 23, 42, 0.8) 100%)",
              border: "1px solid rgba(99, 102, 241, 0.2)",
              boxShadow: "0 4px 20px rgba(0, 0, 0, 0.2)"
            }}
          >
            <div className="flex justify-between items-center mb-4">
              <h4 className="text-lg font-semibold text-indigo-300">Technical Agent</h4>
              <span className={`px-3 py-1 text-xs rounded-full font-bold ${getBadgeColor(technical_agent?.recommendation)}`}>
                {technical_agent?.recommendation || "N/A"}
              </span>
            </div>
            
            <div className="grid grid-cols-2 gap-4 mb-4">
              <div className="text-center p-2 rounded-lg" style={{ background: "rgba(15, 23, 42, 0.5)" }}>
                <p className="text-gray-400 text-xs">RSI</p>
                <p className="text-white font-bold">{technical_agent?.rsi?.toFixed(2) || "N/A"}</p>
              </div>
              <div className="text-center p-2 rounded-lg" style={{ background: "rgba(15, 23, 42, 0.5)" }}>
                <p className="text-gray-400 text-xs">MACD</p>
                <p className="text-white font-bold">{technical_agent?.macd?.toFixed(2) || "N/A"}</p>
              </div>
            </div>
            
            <p className="text-gray-200 text-sm">{technical_agent?.recommendation || "No analysis"}</p>
          </div>

          {/* Sentiment Agent */}
          <div
            className="rounded-xl p-5 transition-all duration-300 hover:scale-[1.02] hover:shadow-2xl backdrop-blur-sm"
            style={{
              background: "linear-gradient(135deg, rgba(30, 41, 59, 0.7) 0%, rgba(15, 23, 42, 0.8) 100%)",
              border: "1px solid rgba(99, 102, 241, 0.2)",
              boxShadow: "0 4px 20px rgba(0, 0, 0, 0.2)"
            }}
          >
            <div className="flex justify-between items-center mb-4">
              <h4 className="text-lg font-semibold text-indigo-300">Sentiment Agent</h4>
              <span className={`text-sm font-bold ${getSentimentColor(sentiment_agent?.overall_sentiment)}`}>
                {sentiment_agent?.overall_sentiment?.toUpperCase() || "N/A"}
              </span>
            </div>
            
            <div className="mb-4">
              <p className="text-gray-400 text-xs mb-2">Confidence</p>
              <p className="text-white font-bold">{sentiment_agent?.overall_confidence?.toFixed(1) || "N/A"}%</p>
            </div>
            
            <p className="text-gray-200 text-sm mb-3">{sentiment_agent?.article_summary || "No sentiment analysis"}</p>
            
            <div className="text-xs text-gray-400">
              <strong>Headlines:</strong>
              <ul className="list-disc list-inside mt-1 space-y-1">
                {(sentiment_agent?.news_headlines || []).slice(0, 3).map((headline, idx) => (
                  <li key={idx} className="truncate">{headline}</li>
                ))}
              </ul>
            </div>
          </div>

          {/* Risk Agent */}
          <div
            className="rounded-xl p-5 transition-all duration-300 hover:scale-[1.02] hover:shadow-2xl backdrop-blur-sm"
            style={{
              background: "linear-gradient(135deg, rgba(30, 41, 59, 0.7) 0%, rgba(15, 23, 42, 0.8) 100%)",
              border: "1px solid rgba(99, 102, 241, 0.2)",
              boxShadow: "0 4px 20px rgba(0, 0, 0, 0.2)"
            }}
          >
            <div className="flex justify-between items-center mb-4">
              <h4 className="text-lg font-semibold text-indigo-300">Risk Agent</h4>
              <span className={`text-sm font-bold ${getRiskColor(risk_agent?.risk_level)}`}>
                {risk_agent?.risk_level || "N/A"}
              </span>
            </div>
            
            <div className="grid grid-cols-2 gap-4 mb-4">
              <div className="text-center p-2 rounded-lg" style={{ background: "rgba(15, 23, 42, 0.5)" }}>
                <p className="text-gray-400 text-xs">Volatility</p>
                <p className="text-white font-bold">{(risk_agent?.volatility * 100)?.toFixed(1) || "N/A"}%</p>
              </div>
              <div className="text-center p-2 rounded-lg" style={{ background: "rgba(15, 23, 42, 0.5)" }}>
                <p className="text-gray-400 text-xs">Sharpe</p>
                <p className="text-white font-bold">{risk_agent?.sharpe_ratio?.toFixed(2) || "N/A"}</p>
              </div>
            </div>
            
            <div className="grid grid-cols-2 gap-4 text-xs">
              <div>
                <p className="text-gray-400">Stop Loss</p>
                <p className="text-red-400">-{(risk_agent?.stop_loss_pct * 100)?.toFixed(1)}%</p>
              </div>
              <div>
                <p className="text-gray-400">Take Profit</p>
                <p className="text-green-400">+{(risk_agent?.take_profit_pct * 100)?.toFixed(1)}%</p>
              </div>
            </div>
          </div>

          {/* Portfolio Agent */}
          <div
            className="rounded-xl p-5 transition-all duration-300 hover:scale-[1.02] hover:shadow-2xl backdrop-blur-sm"
            style={{
              background: "linear-gradient(135deg, rgba(30, 41, 59, 0.7) 0%, rgba(15, 23, 42, 0.8) 100%)",
              border: "1px solid rgba(99, 102, 241, 0.2)",
              boxShadow: "0 4px 20px rgba(0, 0, 0, 0.2)"
            }}
          >
            <div className="flex justify-between items-center mb-4">
              <h4 className="text-lg font-semibold text-indigo-300">Portfolio Agent</h4>
              <span className={`px-3 py-1 text-xs rounded-full font-bold ${getBadgeColor(portfolio_agent?.action)}`}>
                {portfolio_agent?.action || "N/A"}
              </span>
            </div>
            
            <div className="mb-4">
              <p className="text-gray-400 text-xs mb-2">Position Size</p>
              <p className="text-white font-bold">{((portfolio_agent?.position_size || 0) * 100)?.toFixed(1)}%</p>
            </div>
            
            <p className="text-gray-200 text-sm">{portfolio_agent?.meta?.reason || "No clear signal"}</p>
          </div>
        </div>
      </div>

      {/* Debate Agent - Bull vs Bear Case */}
      <div 
        className="rounded-2xl p-6 border backdrop-blur-sm"
        style={{
          background: "linear-gradient(135deg, rgba(30, 41, 59, 0.9) 0%, rgba(15, 23, 42, 0.95) 100%)",
          border: "1px solid rgba(99, 102, 241, 0.3)",
          boxShadow: "0 8px 32px rgba(99, 102, 241, 0.15)"
        }}
      >
        <div className="flex items-center mb-6">
          <BarChart3 className="w-8 h-8 text-indigo-400 mr-3" />
          <h3 className="text-2xl font-bold text-indigo-300">Market Debate Analysis</h3>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          {/* Bull Case */}
          <div
            className="rounded-xl p-5 transition-all duration-300 hover:scale-[1.02] backdrop-blur-sm"
            style={{
              background: "linear-gradient(135deg, rgba(34, 197, 94, 0.1) 0%, rgba(21, 128, 61, 0.05) 100%)",
              border: "1px solid rgba(34, 197, 94, 0.3)",
              boxShadow: "0 4px 20px rgba(34, 197, 94, 0.1)"
            }}
          >
            <h4 className="text-lg font-semibold text-green-400 mb-4 flex items-center">
              <TrendingUp className="w-5 h-5 mr-2" />
              Bull Case
            </h4>
            <ul className="space-y-3">
              {(debate_agent?.bull_case || []).map((point, idx) => (
                <li key={idx} className="flex items-start text-sm text-green-300">
                  <span className="text-green-400 mr-2 mt-1">✓</span>
                  {point}
                </li>
              ))}
            </ul>
          </div>

          {/* Bear Case */}
          <div
            className="rounded-xl p-5 transition-all duration-300 hover:scale-[1.02] backdrop-blur-sm"
            style={{
              background: "linear-gradient(135deg, rgba(239, 68, 68, 0.1) 0%, rgba(185, 28, 28, 0.05) 100%)",
              border: "1px solid rgba(239, 68, 68, 0.3)",
              boxShadow: "0 4px 20px rgba(239, 68, 68, 0.1)"
            }}
          >
            <h4 className="text-lg font-semibold text-red-400 mb-4 flex items-center">
              <TrendingDown className="w-5 h-5 mr-2" />
              Bear Case
            </h4>
            <ul className="space-y-3">
              {(debate_agent?.bear_case || []).map((point, idx) => (
                <li key={idx} className="flex items-start text-sm text-red-300">
                  <span className="text-red-400 mr-2 mt-1">⚠</span>
                  {point}
                </li>
              ))}
            </ul>
          </div>
        </div>

        {/* Consensus */}
        <div 
          className="mt-6 p-4 rounded-xl text-center"
          style={{
            background: "linear-gradient(135deg, rgba(99, 102, 241, 0.1) 0%, rgba(139, 92, 246, 0.05) 100%)",
            border: "1px solid rgba(99, 102, 241, 0.3)"
          }}
        >
          <h4 className="text-lg font-semibold text-indigo-300 mb-2">Market Consensus</h4>
          <p className="text-gray-200 text-lg font-semibold">
            {debate_agent?.consensus || "No consensus reached"}
          </p>
        </div>
      </div>
    </div>
  );
};
// --- 🌟 END: MultiAgentAnalysisContent Component ---
// --- 🌟 END: FIXED ChartsAndDataContent Component ---

// --- 🔄 START: Analysis Component (Main) ---
const Analysis = () => {
  const [searchParams] = useSearchParams();
  const navigate = useNavigate();
  const { user } = useAuth();

  const ticker = searchParams.get("ticker") || "TATAMOTORS.NS";
  const startDate = searchParams.get("start") || "2023-01-01";
  const endDate =
    searchParams.get("end") || new Date().toISOString().split("T")[0];

  const [activeTab, setActiveTab] = useState("technical");
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [accordionOpen, setAccordionOpen] = useState(true);

  const API_BASE = "http://127.0.0.1:8000/api/stocks";

  const fetchAnalysis = useCallback(
    async (type) => {
      setLoading(true);
      setError(null);
      setData(null);

      try {
        const endpoint = type;
        const urlBase = `${API_BASE}/${encodeURIComponent(
          ticker
        )}/${endpoint}/`;

        const query =
          type === "technical"
            ? `?start_date=${encodeURIComponent(
              startDate
            )}&end_date=${encodeURIComponent(endDate)}`
            : "";

        await new Promise((res) => setTimeout(res, 700));
        const response = await fetch(`${urlBase}${query}`);

        if (!response.ok) {
          let errMsg = `Failed to fetch ${type} analysis data (Status: ${response.status})`;
          try {
            const json = await response.json();
            if (json) errMsg = json.error || json.message || errMsg;
          } catch (e) {
            /* ignore */
          }
          throw new Error(errMsg);
        }

        const result = await response.json();
        if (result && result.error) {
          setError(result.error);
          return;
        }
        setData(result || {});
      } catch (err) {
        setError(err.message || "An error occurred while fetching data");
      } finally {
        setLoading(false);
      }
    },
    [ticker, startDate, endDate]
  );

  useEffect(() => {
    let endpoint;
    if (activeTab === "technical" || activeTab === "charts") {
      endpoint = "technical";
    } else if (activeTab === "fundamental") {
      endpoint = "financial";
    }

    if (endpoint) {
      const currentDataIsTechnical = data?.price_data;
      const currentDataIsFinancial = data?.ratios;

      if (endpoint === "technical" && !currentDataIsTechnical) {
        fetchAnalysis("technical");
      } else if (endpoint === "financial" && !currentDataIsFinancial) {
        fetchAnalysis("financial");
      } else {
        setLoading(false);
        setError(null);
      }
    } else {
      setLoading(false);
      setError(null);
      setData(null);
    }
  }, [activeTab, fetchAnalysis, data]);

  // ... START: All Plotting Helpers (Unchanged) ...
  const buildCandlestick = (
    dates = [],
    open = [],
    high = [],
    low = [],
    close = [],
    xaxis = "x",
    yaxis = "y"
  ) => ({
    type: "candlestick",
    x: dates,
    open,
    high,
    low,
    close,
    name: "Candlestick",
    increasing: { line: { color: "#10b894" } },
    decreasing: { line: { color: "#ef4444" } },
    xaxis,
    yaxis,
  });
  const buildLine = (
    dates = [],
    y = [],
    name = "",
    color = "#fff",
    dash = "solid",
    width = 2,
    xaxis = "x",
    yaxis = "y"
  ) => ({
    type: "scatter",
    x: dates,
    y,
    mode: "lines",
    line: { color, dash, width },
    name,
    xaxis,
    yaxis,
  });
  const buildBar = (
    dates = [],
    y = [],
    name = "",
    color = "gray",
    opacity = 1,
    xaxis = "x",
    yaxis = "y"
  ) => ({
    type: "bar",
    x: dates,
    y,
    name,
    marker: { color, opacity },
    xaxis,
    yaxis,
  });
  const buildFeatureImportance = (features = {}) => {
    const entries = Object.entries(features || {});
    if (entries.length === 0) return { data: [], layout: {} };
    const sorted = entries
      .sort(([, a], [, b]) => b - a)
      .map(([name, imp]) => ({ name, imp }));
    const y = sorted.map((s) => s.name);
    const x = sorted.map((s) => s.imp);
    return {
      data: [
        {
          type: "bar",
          orientation: "h",
          x,
          y,
          text: x.map((v) => (typeof v === "number" ? v.toFixed(3) : v)),
          textposition: "outside",
          marker: { color: "#6366f1" },
        },
      ],
      layout: {
        title: "Model Feature Importance",
        xaxis: { title: "Importance Score" },
        yaxis: { title: "Features" },
        height: 400,
        template: "plotly_dark",
      },
    };
  };
  const buildConfusionMatrix = (
    matrix = [
      [0, 0],
      [0, 0],
    ]
  ) => ({
    data: [
      {
        type: "heatmap",
        z: matrix,
        x: ["Predicted 0", "Predicted 1"],
        y: ["Actual 0", "Actual 1"],
        colorscale: "Blues",
        text: matrix.map((row) => row.map((cell) => String(cell))),
        texttemplate: "%{text}",
        hoverongaps: false,
      },
    ],
    layout: {
      title: "Prediction Confusion Matrix",
      xaxis: { title: "Predicted Label" },
      yaxis: { title: "Actual Label" },
      height: 400,
      template: "plotly_dark",
    },
  });
  const renderFig1 = (priceData = {}) => {
    const dates = priceData.dates || [];
    const candlestick = buildCandlestick(
      dates,
      priceData.open || [],
      priceData.high || [],
      priceData.low || [],
      priceData.close || [],
      "x",
      "y"
    );
    const support = buildLine(
      dates,
      priceData.support || [],
      "Support Zone",
      "#10b894",
      "dash",
      2,
      "x",
      "y"
    );
    const resistance = buildLine(
      dates,
      priceData.resistance || [],
      "Resistance Zone",
      "#ef4444",
      "dash",
      2,
      "x",
      "y"
    );
    const volume = buildBar(
      dates,
      priceData.volume || [],
      "Volume",
      "#6b7280",
      1,
      "x2",
      "y2"
    );
    const layout = {
      title: `${ticker} Price Action: Support & Resistance Zones`,
      grid: { rows: 2, columns: 1, pattern: "independent" },
      xaxis: { title: "Date", domain: [0, 1] },
      yaxis: { title: "Price", domain: [0.3, 1] },
      xaxis2: { title: "Date", domain: [0, 1], anchor: "y2" },
      yaxis2: { title: "Volume", domain: [0, 0.25] },
      height: 600,
      showlegend: true,
      template: "plotly_dark",
      xaxis_rangeslider_visible: false,
    };
    return { data: [candlestick, support, resistance, volume], layout };
  };
  const renderFig2 = (priceData = {}, macdData = {}) => {
    const dates = priceData.dates || [];
    const candlestick = buildCandlestick(
      dates,
      priceData.open || [],
      priceData.high || [],
      priceData.low || [],
      priceData.close || [],
      "x",
      "y"
    );
    const ema14 = buildLine(
      dates,
      priceData.ema14 || [],
      "EMA 14-day",
      "#3b82f6"
    );
    const ema50 = buildLine(
      dates,
      priceData.ema50 || [],
      "EMA 50-day",
      "#f97316"
    );
    const bbUpper = buildLine(
      dates,
      priceData.bb_upper || [],
      "Bollinger Upper",
      "#a855f7"
    );
    const bbLower = buildLine(
      dates,
      priceData.bb_lower || [],
      "Bollinger Lower",
      "#a855f7"
    );
    const volume = buildBar(
      dates,
      priceData.volume || [],
      "Volume",
      "#6b7280",
      1,
      "x2",
      "y2"
    );
    const macdDates = macdData.dates || [];
    const macdLine = buildLine(
      macdDates,
      macdData.macd || [],
      "MACD",
      "#ef4444"
    );
    const signalLine = buildLine(
      macdDates,
      macdData.signal || [],
      "Signal",
      "#10b894"
    );
    const hist = buildBar(
      macdDates,
      macdData.histogram || [],
      "Histogram",
      "#6b7280",
      0.5,
      "x3",
      "y3"
    );
    const traces = [
      candlestick,
      ema14,
      ema50,
      bbUpper,
      bbLower,
      volume,
      macdLine,
      signalLine,
      hist,
    ];
    const layout = {
      title: `${ticker} Technical Overlay: EMAs, Bollinger Bands & MACD`,
      xaxis: { title: "Date", domain: [0, 1] },
      xaxis2: { matches: "x", showticklabels: false },
      xaxis3: { matches: "x", showticklabels: true },
      yaxis: { title: "Price (INR)", domain: [0.5, 1] },
      yaxis2: { title: "Volume", domain: [0.25, 0.45] },
      yaxis3: { title: "MACD", domain: [0, 0.2] },
      height: 800,
      showlegend: true,
      template: "plotly_dark",
      xaxis_rangeslider_visible: false,
    };
    return { data: traces, layout };
  };
  const renderRSI = (rsiData = { dates: [], values: [] }) => {
    const dates = rsiData.dates || [];
    const rsiTrace = buildLine(dates, rsiData.values || [], "RSI", "#a855f7");
    const layout = {
      title: `${ticker} Relative Strength Index (RSI)`,
      xaxis: { title: "Date" },
      yaxis: { title: "RSI Value", range: [0, 100] },
      height: 400,
      shapes: [],
      template: "plotly_dark",
    };
    if (dates.length > 0) {
      layout.shapes = [
        {
          type: "rect",
          x0: dates[0],
          x1: dates[dates.length - 1],
          y0: 70,
          y1: 100,
          fillcolor: "red",
          opacity: 0.1,
          line_width: 0,
        },
        {
          type: "rect",
          x0: dates[0],
          x1: dates[dates.length - 1],
          y0: 0,
          y1: 30,
          fillcolor: "green",
          opacity: 0.1,
          line_width: 0,
        },
        {
          type: "line",
          x0: dates[0],
          y0: 70,
          x1: dates[dates.length - 1],
          y1: 70,
          line: { color: "red", dash: "dash" },
        },
        {
          type: "line",
          x0: dates[0],
          y0: 30,
          x1: dates[dates.length - 1],
          y1: 30,
          line: { color: "green", dash: "dash" },
        },
      ];
    }
    return { data: [rsiTrace], layout };
  };
  const renderADX = (adxData = { dates: [], values: [] }) => {
    const dates = adxData.dates || [];
    const adxTrace = buildLine(dates, adxData.values || [], "ADX", "#3b82f6");
    const layout = {
      title: `${ticker} Average Directional Index (ADX)`,
      xaxis: { title: "Date" },
      yaxis: { title: "ADX Value" },
      height: 400,
      shapes: [],
      template: "plotly_dark",
    };
    if (dates.length > 0) {
      layout.shapes = [
        {
          type: "rect",
          x0: dates[0],
          x1: dates[dates.length - 1],
          y0: 25,
          y1: 100,
          fillcolor: "orange",
          opacity: 0.1,
          line_width: 0,
        },
        {
          type: "line",
          x0: dates[0],
          y0: 25,
          x1: dates[dates.length - 1],
          y1: 25,
          line: { color: "orange", dash: "dash" },
        },
      ];
    }
    return { data: [adxTrace], layout };
  };
  const renderGenericPlot = (
    plotObj = { data: [], layout: {} },
    height = 600,
    legend = []
  ) => (
    <StyledCard>
      {" "}
      <Plot
        data={Array.isArray(plotObj.data) ? plotObj.data : []}
        layout={{
          ...(plotObj.layout || {}),
          paper_bgcolor: "rgba(0,0,0,0)",
          plot_bgcolor: "rgba(0,0,0,0)",
          font: { color: "white" },
        }}
        style={{ width: "100%", height }}
        config={{
          displayModeBar: true,
          modeBarColor: "#374151",
          responsive: true,
        }}
      />{" "}
      {Array.isArray(legend) && legend.length > 0 && (
        <div className="text-sm text-gray-300 mt-4 border-t border-gray-700 pt-4">
          {" "}
          <strong>Legend:</strong>{" "}
          <ul className="list-disc list-inside mt-2 space-y-1">
            {" "}
            {legend.map((item, idx) => (
              <li key={idx}>{item}</li>
            ))}{" "}
          </ul>{" "}
        </div>
      )}{" "}
    </StyledCard>
  );
  // ... END: All Plotting Helpers ...

  // --- START: renderTechnicalAnalysis (Unchanged) ---
  const renderTechnicalAnalysis = () => {
    if (!data || !data.price_data) {
      return (
        <p className="text-center py-10 text-lg">
          No Technical Data available to display plots.
        </p>
      );
    }
    const fig1Plot = renderFig1(data.price_data);
    const fig2Plot = renderFig2(data.price_data, data.macd_data || {});
    const rsiPlot = renderRSI(data.rsi_data || { dates: [], values: [] });
    const adxPlot = renderADX(data.adx_data || { dates: [], values: [] });
    const impData = buildFeatureImportance(data.feature_importance || {});
    const cmData = buildConfusionMatrix(
      data.confusion_matrix || [
        [0, 0],
        [0, 0],
      ]
    );
    const fig1Legend = [
      "Green Dashed Line: Support Zone (20-day minimum price)",
      "Red Dashed Line: Resistance Zone (20-day maximum price)",
      "Gray Bars: Volume",
    ];
    return (
      <div className="space-y-6">
        <div className="bg-gray-800/70 border border-gray-700/50 rounded-2xl backdrop-blur-lg shadow-xl">
          <div
            className="flex justify-between items-center p-5 cursor-pointer"
            onClick={() => setAccordionOpen(!accordionOpen)}
          >
            <h3 className="text-xl font-semibold flex items-center">
              <Activity className="w-5 h-5 mr-2 text-green-400" />
              Investment Signal Interpretation (Technical)
            </h3>
            <span className="text-2xl">{accordionOpen ? "−" : "+"}</span>
          </div>
          {accordionOpen && (
            <div className="p-6 border-t border-gray-700 space-y-6">
              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
                <div>
                  <h3 className="text-lg font-semibold mb-2 text-indigo-300">
                    RSI
                  </h3>
                  <p>
                    <strong>Value:</strong> {(data.rsi_value ?? 0).toFixed(2)}
                  </p>
                  <p className="text-gray-300 text-sm">
                    {(data.rsi_value ?? 50) > 70
                      ? "Overbought (> 70). Caution advised."
                      : (data.rsi_value ?? 50) < 30
                        ? "Oversold (< 30). Potential entry."
                        : "Neutral."}
                  </p>
                </div>
                <div>
                  <h3 className="text-lg font-semibold mb-2 text-indigo-300">
                    EMAs & MACD
                  </h3>
                  <p className="text-sm">
                    <strong>EMA_14:</strong> ₹{(data.ema14 ?? 0).toFixed(2)}
                  </p>
                  <p className="text-sm">
                    <strong>EMA_50:</strong> ₹{(data.ema50 ?? 0).toFixed(2)}
                  </p>
                  <p className="text-sm">
                    <strong>MACD:</strong> {(data.macd ?? 0).toFixed(2)}
                  </p>
                </div>
                <div>
                  <h3 className="text-lg font-semibold mb-2 text-indigo-300">
                    Support & Resistance
                  </h3>
                  <p className="text-sm">
                    <strong>Support:</strong> ₹
                    {(data.last_support ?? 0).toFixed(2)} (
                    {(data.diff_support ?? 0).toFixed(2)}% from close)
                  </p>
                  <p className="text-sm">
                    <strong>Resistance:</strong> ₹
                    {(data.last_resistance ?? 0).toFixed(2)} (
                    {(data.diff_resistance ?? 0).toFixed(2)}% from close)
                  </p>
                </div>
                <div>
                  <h3 className="text-lg font-semibold mb-2 text-indigo-300">
                    Bollinger Bands
                  </h3>
                  <p className="text-sm">
                    <strong>Upper:</strong> ₹{(data.bb_upper ?? 0).toFixed(2)}
                  </p>
                  <p className="text-sm">
                    <strong>Lower:</strong> ₹{(data.bb_lower ?? 0).toFixed(2)}
                  </p>
                </div>
                <div>
                  <h3 className="text-lg font-semibold mb-2 text-indigo-300">
                    ADX
                  </h3>
                  <p>
                    <strong>Value:</strong> {(data.adx_value ?? 0).toFixed(2)}
                  </p>
                  <p className="text-gray-300 text-sm">
                    {(data.adx_value ?? 0) > 25
                      ? "Strong trend."
                      : "Weak/No trend (< 25)."}
                  </p>
                </div>
                <div>
                  <h3 className="text-lg font-semibold mb-2 text-indigo-300">
                    Model Performance
                  </h3>
                  <p>
                    <strong>Accuracy:</strong>{" "}
                    {(data.model_accuracy ?? 0).toFixed(1)}%
                  </p>
                  <p className="text-gray-300 text-sm">
                    <strong>Key Indicators:</strong>{" "}
                    {data.key_indicators ?? "N/A"}
                  </p>
                </div>
              </div>
              <div className="border-t border-gray-700 pt-4">
                <h3 className="text-xl font-semibold mb-2">Overall Summary</h3>
                <p className="text-gray-200">
                  {data.recommendation ?? "No recommendation available."}
                </p>
              </div>
            </div>
          )}
        </div>
        <h2 className="text-2xl font-bold text-white">
          Technical Visualizations
        </h2>
        {renderGenericPlot(fig1Plot, 600, fig1Legend)}
        {renderGenericPlot(fig2Plot, 800, [])}
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          {renderGenericPlot(rsiPlot, 400, [])}
          {renderGenericPlot(adxPlot, 400, [])}
        </div>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          <StyledCard>
            <Plot
              data={impData.data || []}
              layout={{
                ...(impData.layout || {}),
                paper_bgcolor: "rgba(0,0,0,0)",
                plot_bgcolor: "rgba(0,0,0,0)",
                font: { color: "white" },
              }}
              style={{ width: "100%", height: 400 }}
              config={{ displayModeBar: false, responsive: true }}
            />
            <div className="text-sm text-gray-300 mt-2">
              <ul className="list-disc list-inside">
                <li>
                  Bars: Importance scores for each feature in the Random Forest
                  model
                </li>
              </ul>
            </div>
          </StyledCard>
          <StyledCard>
            <Plot
              data={cmData.data || []}
              layout={{
                ...(cmData.layout || {}),
                paper_bgcolor: "rgba(0,0,0,0)",
                plot_bgcolor: "rgba(0,0,0,0)",
                font: { color: "white" },
              }}
              style={{ width: "100%", height: 400 }}
              config={{ displayModeBar: false, responsive: true }}
            />
            <div className="text-sm text-gray-300 mt-2">
              <ul className="list-disc list-inside">
                <li>Confusion matrix for model predictions</li>
              </ul>
            </div>
          </StyledCard>
        </div>
      </div>
    );
  };
  // --- END: renderTechnicalAnalysis (Unchanged) ---

  // --- 🌟 START: FIXED normalizeStatementData ---
  const normalizeStatementData = (statementObject) => {
    // This function now correctly parses the OBJECT { "2023-12-31 00:00:00": { "Metric": Value }, ... }
    // format from your `financial_analysis.py`'s `_df_to_dict` function.
    if (
      !statementObject ||
      typeof statementObject !== "object" ||
      Object.keys(statementObject).length === 0
    ) {
      return { tableData: [], revenueChartData: [] };
    }

    try {
      // The keys are the dates (e.g., "2023-12-31 00:00:00")
      const allDateKeys = Object.keys(statementObject);

      // Get all unique metric names from the first date entry
      const firstDateKey = allDateKeys[0];
      if (
        !statementObject[firstDateKey] ||
        typeof statementObject[firstDateKey] !== "object"
      ) {
        return { tableData: [], revenueChartData: [] }; // Malformed
      }
      const allMetrics = Object.keys(statementObject[firstDateKey]);

      // 1. Build the table data (array of {Period, Metric1, Metric2, ...})
      const tableData = allDateKeys.map((dateKey) => {
        const row = { Period: dateKey.split(" ")[0] }; // Format to "2023-12-31"
        const metricsForThisDate = statementObject[dateKey] || {};

        allMetrics.forEach((metric) => {
          row[metric] = metricsForThisDate[metric] ?? null;
        });

        return row;
      });

      // 2. Build the revenue chart data
      const revenueChartData = allDateKeys
        .map((dateKey) => ({
          x: dateKey.split(" ")[0],
          y: statementObject[dateKey]?.["Total Revenue"] ?? 0,
        }))
        .reverse(); // Reverse to be chronological (oldest to newest)

      // 3. Sort tableData to be newest first
      tableData.sort((a, b) => new Date(b.Period) - new Date(a.Period));

      return { tableData, revenueChartData };
    } catch (e) {
      console.error("Error in normalizeStatementData:", e, statementObject);
      return { tableData: [], revenueChartData: [] }; // Return empty on error
    }
  };
  // --- 🌟 END: FIXED normalizeStatementData ---

  // --- These lines call the fixed function ---
  const incomeData = normalizeStatementData(data?.income_statement ?? {});
  const balanceData = normalizeStatementData(data?.balance_sheet ?? {});
  const cashflowData = normalizeStatementData(data?.cash_flow ?? {});

  // --- START: Main Render (Unchanged) ---
  return (
    <div className="min-h-screen bg-gray-900 text-white p-4 md:p-8">
      <div
        className="absolute inset-0 z-0 opacity-10"
        style={{
          backgroundImage: "radial-gradient(#4f46e5 0.5px, transparent 0.5px)",
          backgroundSize: "15px 15px",
        }}
      />
      <div className="max-w-7xl mx-auto relative z-10">
        <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center mb-4">
          <div>
            <h1 className="text-4xl font-bold mb-2">Stock Analysis</h1>
            <p className="text-2xl font-light text-indigo-400">{ticker}</p>
          </div>
          <button
            onClick={() => navigate("/")}
            className="border border-gray-600 text-white px-3 py-2 rounded-lg text-sm hover:bg-gray-700 transition duration-150"
          >
            Back to Home
          </button>
        </div>

        <div className="flex space-x-1 mb-5 border-b border-gray-700 changeFontSize">
          <TabButton
            class="changeFontSize"
            label="Technical Analysis"
            icon={TrendingUp}
            isActive={activeTab === "technical"}
            onClick={() => setActiveTab("technical")}
          />
          <TabButton
            label="Fundamental Analysis"
            icon={BookOpen}
            isActive={activeTab === "fundamental"}
            onClick={() => setActiveTab("fundamental")}
          />
          <TabButton
            label="Market News"
            icon={Newspaper}
            isActive={activeTab === "news"}
            onClick={() => setActiveTab("news")}
          />
          <TabButton
            label="Charts & Data"
            icon={ChartPie}
            isActive={activeTab === "charts"}
            onClick={() => setActiveTab("charts")}
          />
          <TabButton
            label="Multi-Agent Analysis"
            icon={Users}
            isActive={activeTab === "multi-agent"}
            onClick={() => setActiveTab("multi-agent")}
          />
          <TabButton
            label="Institutional Analysis"
            icon={Building}
            isActive={activeTab === "institutional"}
            onClick={() => setActiveTab("institutional")}
          />
        </div>

        {/* Conditional Content Rendering */}
        <div>
          {/* Technical Tab */}
          {activeTab === "technical" &&
            (loading ? (
              <div className="flex items-center justify-center h-96">
                <RefreshCcw className="animate-spin w-8 h-8 mr-3 text-indigo-400" />
              </div>
            ) : error ? (
              <p className="text-red-400">{error}</p>
            ) : (
              renderTechnicalAnalysis()
            ))}

          {/* Fundamental Tab */}
          {activeTab === "fundamental" &&
            (loading ? (
              <div className="flex items-center justify-center h-96">
                <RefreshCcw className="animate-spin w-8 h-8 mr-3 text-indigo-400" />
              </div>
            ) : error ? (
              <p className="text-red-400">{error}</p>
            ) : (
              <FinancialAnalysisContent
                data={data}
                ticker={ticker}
                loading={loading}
                normalizedIncomeStatement={incomeData.tableData}
                normalizedBalanceSheet={balanceData.tableData}
                normalizedCashFlow={cashflowData.tableData}
                revenueChartData={incomeData.revenueChartData}
              />
            ))}

          {/* News Tab */}
          {activeTab === "news" && <MarketNewsContent ticker={ticker} />}

          {/* Charts & Data Tab */}
          {activeTab === "charts" &&
            (loading ? (
              <div className="flex items-center justify-center h-96">
                <RefreshCcw className="animate-spin w-8 h-8 mr-3 text-indigo-400" />
              </div>
            ) : error ? (
              <p className="text-red-400">{error}</p>
            ) : (
              <ChartsAndDataContent
                data={data}
                ticker={ticker}
                renderGenericPlot={renderGenericPlot}
                buildLine={buildLine}
              />
            ))}
          {/* Multi-Agent Analysis Tab */}
          {activeTab === "multi-agent" && (
            <MultiAgentAnalysisContent ticker={ticker} />
          )}

          {/* Institutional Analysis Tab */}
          {activeTab === "institutional" && (
            <InstitutionalAnalysisContent ticker={ticker} />
          )}
        </div>
      </div>

      {/* Footer (Unchanged) */}
      <footer className="bg-gradient-to-r from-gray-900 to-black text-white py-16 mt-16 relative z-10">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 text-center">
          <div className="mb-8">
            <h3 className="text-2xl font-bold mb-4 bg-gradient-to-r from-blue-400 to-green-400 bg-clip-text text-transparent">
              AI Stock Intelligence Platform
            </h3>
            <p className="text-gray-400 max-w-2xl mx-auto">
              Advanced artificial intelligence meets professional trading
              analytics
            </p>
          </div>
          <div className="border-t border-gray-800 pt-8">
            <p className="text-lg mb-2">
              Built with cutting-edge React, Tailwind CSS, and AI Technologies
            </p>
            <p className="text-sm text-gray-500">
              ⚠ For educational and research purposes only. Not financial
              advice. Trading involves risk.
            </p>
          </div>
        </div>
      </footer>
    </div>
  );
};

// Helper component for Tab Buttons
const TabButton = ({ label, icon: Icon, isActive, onClick }) => (
  <button
    onClick={onClick}
    className={`flex items-center space-x-2 px-4 py-3 font-semibold text-sm transition-all duration-200 ${isActive
      ? "border-b-2 border-indigo-400 text-indigo-400"
      : "text-gray-400 hover:text-white"
      }`}
  >
    <Icon className="w-5 h-5" />
    <span>{label}</span>
  </button>
);

export default Analysis;
