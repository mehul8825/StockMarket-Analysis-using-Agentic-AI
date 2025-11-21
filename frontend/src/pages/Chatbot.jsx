import React, { useState, useEffect, useRef } from "react";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import { useAuth } from "../context/AuthContext.jsx";
import {
  Send,
  Loader2,
  RefreshCcw,
  Edit2,
  Trash2,
  MessageSquare,
  LogOut,
  Menu,
  X,
  Search,
  BookOpen,
  PenTool,
  CheckCircle,
} from "lucide-react";

// --- Markdown Renderer using react-markdown ---
const renderMarkdown = (text) => {
  if (!text) return null;
  return (
    <ReactMarkdown
      remarkPlugins={[remarkGfm]}
      components={{
        h1: ({ children }) => (
          <h1 style={{ color: "#ffffff", fontSize: "20px", margin: "20px 0 16px 0", fontWeight: 700, borderBottom: "1px solid #374151", paddingBottom: "4px" }}>
            {children}
          </h1>
        ),
        h2: ({ children }) => (
          <h2 style={{ color: "#f9fafb", fontSize: "18px", margin: "16px 0 12px 0", fontWeight: 600, borderBottom: "1px solid #374151", paddingBottom: "4px" }}>
            {children}
          </h2>
        ),
        h3: ({ children }) => (
          <h3 style={{ color: "#e0e7ff", fontSize: "16px", margin: "12px 0 8px 0", fontWeight: 600, borderBottom: "1px solid #374151", paddingBottom: "4px" }}>
            {children}
          </h3>
        ),
        p: ({ children }) => (
          <p style={{ margin: "12px 0", color: "#e5e7eb", fontSize: "14px", lineHeight: 1.6 }}>{children}</p>
        ),
        strong: ({ children }) => (
          <strong style={{ fontWeight: 600, color: "#f9fafb" }}>{children}</strong>
        ),
        em: ({ children }) => (
          <em style={{ fontStyle: "italic", color: "#d1d5db" }}>{children}</em>
        ),
        code: ({ children, inline }) => inline ? (
          <code style={{ backgroundColor: "rgba(55, 65, 81, 0.5)", padding: "2px 6px", borderRadius: "4px", fontFamily: "monospace", color: "#a5b4fc", fontSize: "13px", border: "1px solid #4b5563" }}>
            {children}
          </code>
        ) : (
          <code style={{ backgroundColor: "#111827", color: "#d1d5db", padding: "16px", borderRadius: "8px", overflow: "auto", border: "1px solid #374151", fontFamily: "monospace", fontSize: "13px", lineHeight: 1.4, display: "block", margin: "12px 0" }}>
            {children}
          </code>
        ),
        pre: ({ children }) => (
          <pre style={{ backgroundColor: "#111827", color: "#d1d5db", padding: "16px", borderRadius: "8px", overflow: "auto", border: "1px solid #374151", fontFamily: "monospace", fontSize: "13px", lineHeight: 1.4, margin: "12px 0" }}>
            {children}
          </pre>
        ),
        blockquote: ({ children }) => (
          <blockquote style={{ borderLeft: "3px solid #4f46e5", paddingLeft: "12px", color: "#9ca3af", margin: "12px 0", fontStyle: "italic" }}>
            {children}
          </blockquote>
        ),
        a: ({ children, href }) => (
          <a href={href} style={{ color: "#a5b4fc", textDecoration: "underline", wordBreak: "break-all" }} target="_blank" rel="noopener noreferrer">
            {children}
          </a>
        ),
        ul: ({ children }) => (
          <ul style={{ margin: "8px 0", paddingLeft: "20px", listStyleType: "disc" }}>{children}</ul>
        ),
        ol: ({ children }) => (
          <ol style={{ margin: "8px 0", paddingLeft: "20px", listStyleType: "decimal" }}>{children}</ol>
        ),
        li: ({ children }) => (
          <li style={{ color: "#d1d5db", margin: "4px 0" }}>{children}</li>
        ),
        table: ({ children }) => (
          <table style={{ borderCollapse: "collapse", margin: "12px 0", width: "100%", border: "1px solid #4b5563" }}>{children}</table>
        ),
        th: ({ children }) => (
          <th style={{ border: "1px solid #4b5563", padding: "8px", textAlign: "left", backgroundColor: "#374151", color: "#f9fafb" }}>{children}</th>
        ),
        td: ({ children }) => (
          <td style={{ border: "1px solid #4b5563", padding: "8px", color: "#d1d5db" }}>{children}</td>
        ),
      }}
    >
      {text}
    </ReactMarkdown>
  );
};

// --- AI Stock Analysis Formatter ---
const formatStockAnalysis = (rawText) => {
  if (!rawText.startsWith("Here are today's top-performing stocks")) {
    return renderMarkdown(rawText);
  }
  try {
    const lines = rawText.split("\n");
    const intro = lines[0];
    const conclusionIndex = lines.findIndex((line) =>
      line.startsWith("These results reflect")
    );
    const conclusion = lines.slice(conclusionIndex).join("\n");
    const stockLines = lines
      .slice(1, conclusionIndex)
      .filter((line) => line.trim() !== "");
    const stocks = [];
    for (let i = 0; i < stockLines.length; i += 3) {
      if (stockLines[i] && stockLines[i + 1] && stockLines[i + 2]) {
        stocks.push({
          rawName: stockLines[i],
          rawScore: stockLines[i + 1],
          rawBenchmark: stockLines[i + 2],
        });
      }
    }
    const formattedStocks = stocks.map((stock, index) => {
      const nameMatch = stock.rawName.match(/\*\*(.*?)\s*\(([^)]+)\)\*\*/);
      const scoreMatch = stock.rawScore.match(/Score: ([\d.]+)/);
      const benchmarkMatch = stock.rawBenchmark.match(/Benchmark: (.*)/);
      if (nameMatch && scoreMatch && benchmarkMatch) {
        return {
          id: index,
          company: nameMatch[1].trim(),
          ticker: nameMatch[2].trim(),
          score: parseFloat(scoreMatch[1]),
          benchmark: benchmarkMatch[1].trim(),
        };
      }
      return {
        id: index,
        raw: [stock.rawName, stock.rawScore, stock.rawBenchmark].join("\n"),
      };
    });
    return (
      <div style={{ display: "flex", flexDirection: "column", gap: "16px" }}>
        <p style={{ color: "#e5e7eb", fontSize: "14px", marginBottom: "16px" }}>{intro}</p>
        <ul style={{ display: "flex", flexDirection: "column", gap: "12px", padding: 0, margin: 0, listStyle: "none" }}>
          {formattedStocks.map((stock) => (
            <li
              key={stock.id}
              style={{
                backgroundColor: "rgba(55, 65, 81, 0.5)",
                padding: "16px",
                borderRadius: "8px",
                border: "1px solid #4b5563",
                boxShadow: "0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -1px rgba(0, 0, 0, 0.06)",
                transition: "transform 0.2s ease-in-out",
              }}
              onMouseOver={(e) => { e.currentTarget.style.transform = "translateY(-2px)"; }}
              onMouseOut={(e) => { e.currentTarget.style.transform = "translateY(0)"; }}
            >
              {stock.raw ? (
                <p style={{ color: "#d1d5db", fontStyle: "italic", fontSize: "14px", whiteSpace: "pre-wrap", margin: 0 }}>
                  {stock.raw}
                </p>
              ) : (
                <>
                  <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", marginBottom: "8px" }}>
                    <h4 style={{ fontSize: "16px", fontWeight: 600, color: "#a5b4fc", margin: 0 }}>
                      {stock.company}{" "}
                      <span style={{ fontSize: "14px", fontWeight: 500, color: "#9ca3af" }}>
                        ({stock.ticker})
                      </span>
                    </h4>
                    <span style={{
                      backgroundColor: "#4f46e5",
                      color: "#e0e7ff",
                      fontSize: "12px",
                      fontWeight: 600,
                      padding: "4px 12px",
                      borderRadius: "20px",
                      boxShadow: "0 2px 4px rgba(79, 70, 229, 0.3)",
                    }}>
                      Score: {stock.score.toFixed(2)}
                    </span>
                  </div>
                  <p style={{ fontSize: "14px", color: "#9ca3af", margin: 0 }}>
                    <strong style={{ color: "#d1d5db" }}>Benchmark:</strong>{" "}
                    {stock.benchmark}
                  </p>
                </>
              )}
            </li>
          ))}
        </ul>
        <p style={{
          fontSize: "12px",
          color: "#9ca3af",
          marginTop: "16px",
          fontStyle: "italic",
          whiteSpace: "pre-line",
          margin: 0,
        }}>
          {conclusion}
        </p>
      </div>
    );
  } catch (error) {
    console.error("Failed to parse stock data:", error);
    return renderMarkdown(rawText);
  }
};

// --- Perplexity-Style Progressive Thinking Steps Component ---
const ThinkingSteps = ({ messages }) => {
  const toolCalls = messages.filter(m => m.sender === "tool_call");
  const toolResults = messages.filter(m => m.sender === "tool");
  
  const getToolIcon = (toolName) => {
    if (toolName?.toLowerCase().includes('search') || toolName?.toLowerCase().includes('web')) {
      return <Search style={{ width: "14px", height: "14px" }} />;
    }
    if (toolName?.toLowerCase().includes('fetch') || toolName?.toLowerCase().includes('read')) {
      return <BookOpen style={{ width: "14px", height: "14px" }} />;
    }
    return <PenTool style={{ width: "14px", height: "14px" }} />;
  };

  const getStepLabel = (toolName) => {
    if (toolName?.toLowerCase().includes('search') || toolName?.toLowerCase().includes('web')) {
      return "Searching the web";
    }
    if (toolName?.toLowerCase().includes('technical')) {
      return "Analyzing technical indicators";
    }
    if (toolName?.toLowerCase().includes('fundamental')) {
      return "Analyzing fundamentals";
    }
    if (toolName?.toLowerCase().includes('lstm') || toolName?.toLowerCase().includes('forecast')) {
      return "Forecasting with LSTM";
    }
    return "Processing data";
  };

  return (
    <div style={{
      backgroundColor: "#1f2937",
      borderRadius: "12px",
      padding: "16px",
      marginBottom: "16px",
      border: "1px solid #374151",
      boxShadow: "0 2px 8px rgba(0, 0, 0, 0.2)",
    }}>
      {toolCalls.map((call, idx) => {
        const metadata = call.metadata || {};
        const toolName = metadata.tool_name || "Unknown Tool";
        const toolArgs = metadata.tool_args || {};
        const hasResult = toolResults.some(r => r.metadata?.tool_name === toolName);
        
        return (
          <div key={call.id} style={{ marginBottom: idx < toolCalls.length - 1 ? "12px" : "0" }}>
            {/* Step header */}
            <div style={{
              display: "flex",
              alignItems: "center",
              gap: "8px",
              marginBottom: "8px",
            }}>
              <div style={{
                width: "20px",
                height: "20px",
                borderRadius: "50%",
                backgroundColor: hasResult ? "#10b981" : "#3b82f6",
                display: "flex",
                alignItems: "center",
                justifyContent: "center",
                color: "white",
                flexShrink: 0,
              }}>
                {hasResult ? (
                  <CheckCircle style={{ width: "12px", height: "12px" }} />
                ) : (
                  getToolIcon(toolName)
                )}
              </div>
              <span style={{
                color: "#f9fafb",
                fontSize: "14px",
                fontWeight: 500,
              }}>
                {getStepLabel(toolName)}
              </span>
            </div>

            {/* Tool arguments display */}
            {toolArgs && Object.keys(toolArgs).length > 0 && (
              <div style={{
                marginLeft: "28px",
                marginBottom: "8px",
              }}>
                {toolArgs.company_name && (
                  <div style={{
                    backgroundColor: "rgba(59, 130, 246, 0.1)",
                    border: "1px solid rgba(59, 130, 246, 0.3)",
                    borderRadius: "6px",
                    padding: "6px 10px",
                    display: "inline-flex",
                    alignItems: "center",
                    gap: "6px",
                    fontSize: "13px",
                    color: "#93c5fd",
                  }}>
                    <Search style={{ width: "12px", height: "12px" }} />
                    {toolArgs.company_name}
                  </div>
                )}
                {toolArgs.query && (
                  <div style={{
                    backgroundColor: "rgba(59, 130, 246, 0.1)",
                    border: "1px solid rgba(59, 130, 246, 0.3)",
                    borderRadius: "6px",
                    padding: "6px 10px",
                    display: "inline-flex",
                    alignItems: "center",
                    gap: "6px",
                    fontSize: "13px",
                    color: "#93c5fd",
                  }}>
                    <Search style={{ width: "12px", height: "12px" }} />
                    {toolArgs.query}
                  </div>
                )}
              </div>
            )}

            {/* Result preview (if available) */}
            {hasResult && (
              <div style={{
                marginLeft: "28px",
                fontSize: "12px",
                color: "#10b981",
                display: "flex",
                alignItems: "center",
                gap: "6px",
              }}>
                <CheckCircle style={{ width: "12px", height: "12px" }} />
                <span>Completed</span>
              </div>
            )}

            {/* Loading state */}
            {!hasResult && (
              <div style={{
                marginLeft: "28px",
                fontSize: "12px",
                color: "#9ca3af",
                display: "flex",
                alignItems: "center",
                gap: "6px",
              }}>
                <Loader2 style={{ width: "12px", height: "12px", animation: "spin 1s linear infinite" }} />
                <span>Processing...</span>
              </div>
            )}
          </div>
        );
      })}

      {/* Writing answer step (shows when all tools complete) */}
      {toolCalls.length > 0 && toolResults.length >= toolCalls.length && (
        <div style={{ marginTop: "12px", paddingTop: "12px", borderTop: "1px solid #374151" }}>
          <div style={{
            display: "flex",
            alignItems: "center",
            gap: "8px",
          }}>
            <div style={{
              width: "20px",
              height: "20px",
              borderRadius: "50%",
              backgroundColor: "#8b5cf6",
              display: "flex",
              alignItems: "center",
              justifyContent: "center",
              color: "white",
              flexShrink: 0,
            }}>
              <PenTool style={{ width: "12px", height: "12px" }} />
            </div>
            <span style={{
              color: "#f9fafb",
              fontSize: "14px",
              fontWeight: 500,
            }}>
              Writing answer
            </span>
          </div>
        </div>
      )}
    </div>
  );
};

// --- Chat Bubble Components ---
const UserMessage = ({ message, time }) => (
  <div style={{ display: "flex", justifyContent: "flex-end", marginBottom: "20px", animation: "slideInRight 0.3s ease-out" }}>
    <div style={{
      backgroundColor: "#4f46e5",
      color: "white",
      borderRadius: "18px 18px 4px 18px",
      padding: "14px 16px",
      maxWidth: "70%",
      boxShadow: "0 4px 12px rgba(79, 70, 229, 0.4), 0 2px 4px rgba(0, 0, 0, 0.1)",
      position: "relative",
      overflow: "hidden",
    }}>
      <p style={{ fontSize: "14px", whiteSpace: "pre-line", margin: 0, lineHeight: 1.5 }}>{message}</p>
      <span style={{
        fontSize: "11px",
        color: "#c7d2fe",
        display: "block",
        textAlign: "right",
        marginTop: "6px",
        opacity: 0.9,
      }}>
        {time}
      </span>
    </div>
  </div>
);

const AIMessage = ({ children, time }) => (
  <div style={{ display: "flex", justifyContent: "flex-start", marginBottom: "20px", animation: "slideInLeft 0.3s ease-out" }}>
    <div style={{
      backgroundColor: "#1f2937",
      color: "#f9fafb",
      borderRadius: "18px 18px 18px 4px",
      padding: "16px",
      maxWidth: "75%",
      boxShadow: "0 4px 12px rgba(0, 0, 0, 0.2), 0 2px 4px rgba(0, 0, 0, 0.1)",
      border: "1px solid rgba(75, 85, 99, 0.3)",
      position: "relative",
      overflow: "hidden",
    }}>
      <div style={{ opacity: 0.05, position: "absolute", top: 0, left: 0, right: 0, bottom: 0, background: "linear-gradient(135deg, #4f46e5 0%, #7c3aed 100%)" }} />
      <div style={{ position: "relative", zIndex: 1 }}>
        {children}
      </div>
      <span style={{
        fontSize: "11px",
        color: "#9ca3af",
        display: "block",
        textAlign: "left",
        marginTop: "10px",
        opacity: 0.8,
      }}>
        {time}
      </span>
    </div>
  </div>
);

const LoadingMessage = ({ text, time }) => (
  <div style={{ display: "flex", justifyContent: "flex-start", marginBottom: "20px" }}>
    <div style={{
      backgroundColor: "#1f2937",
      color: "#d1d5db",
      borderRadius: "18px 18px 18px 4px",
      padding: "14px 16px",
      maxWidth: "70%",
      boxShadow: "inset 0 2px 4px 0 rgba(0, 0, 0, 0.05)",
      border: "1px solid rgba(55, 65, 81, 0.5)",
      display: "flex",
      alignItems: "center",
    }}>
      <Loader2 style={{ animation: "spin 1s linear infinite", marginRight: "12px", flexShrink: 0, color: "#9ca3af", width: "20px", height: "20px" }} />
      <p style={{ fontSize: "14px", fontStyle: "italic", margin: 0 }}>{text}</p>
      {time && (
        <span style={{ fontSize: "11px", color: "#6b7280", marginLeft: "auto", marginTop: "4px", paddingLeft: "12px" }}>
          {time}
        </span>
      )}
    </div>
  </div>
);

// --- Empty State Component ---
const EmptyState = () => (
  <div style={{
    display: "flex",
    flexDirection: "column",
    alignItems: "center",
    justifyContent: "center",
    height: "100%",
    textAlign: "center",
    color: "#6b7280",
    animation: "fadeIn 0.5s ease-in",
  }}>
    <div style={{ width: "80px", height: "80px", marginBottom: "20px", opacity: 0.5 }}>
      <MessageSquare style={{ width: "100%", height: "100%", color: "#4b5563" }} />
    </div>
    <h3 style={{ fontSize: "24px", fontWeight: 600, color: "#d1d5db", margin: "0 0 8px 0" }}>
      Start a conversation
    </h3>
    <p style={{ fontSize: "14px", margin: 0, maxWidth: "300px" }}>Send a message to begin chatting with Signalist AI.</p>
  </div>
);

// --- Main Chatbot Component ---
function Chatbot() {
  const { api, user, logout } = useAuth();
  const [conversations, setConversations] = useState([]);
  const [selectedConvo, setSelectedConvo] = useState(null);
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const [editingTitle, setEditingTitle] = useState(null);
  const [newTitle, setNewTitle] = useState("");
  const [isSidebarOpen, setIsSidebarOpen] = useState(false);
  const [error, setError] = useState(null);
  const messagesEndRef = useRef(null);

  // Load conversations when user changes
  useEffect(() => {
    if (user) {
      loadConversations();
    }
  }, [user]);

  const loadConversations = async () => {
    try {
      const { data } = await api.get("conversations/");
      setConversations(data);
    } catch (err) {
      console.error("Failed to load conversations:", err);
      setError(err.response?.data || { error: "Failed to load conversations" });
    }
  };

  // Create new conversation only if current one has messages
  const createNewConvo = async () => {
    if (selectedConvo && messages.length === 0) {
      setIsSidebarOpen(false);
      return;
    }

    try {
      const { data } = await api.post("conversations/", { title: "New Chat" });
      const newConvo = data;
      setConversations([newConvo, ...conversations]);
      setSelectedConvo(newConvo);
      setMessages([]);
      setInput("");
      setIsSidebarOpen(false);
    } catch (err) {
      console.error("Failed to create conversation:", err);
      setError(err.response?.data || { error: "Failed to create conversation" });
    }
  };

  // Load messages for a conversation
  const loadMessages = async (convo) => {
    setSelectedConvo(convo);
    try {
      const { data } = await api.get("messages/");
      const convoMessages = (data || []).filter(
        (msg) => msg.conversation === convo.id
      );
      setMessages(convoMessages);
    } catch (err) {
      console.error("Failed to load messages:", err);
      setError(err.response?.data || { error: "Failed to load messages" });
    }
  };

  // Scroll to bottom
  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  };

  useEffect(scrollToBottom, [messages]);

  // Send message
  const handleSend = async () => {
    if (!input.trim() || loading) return;

    const userText = input.trim();
    setInput("");
    setLoading(true);
    setError(null);
    try {
      const { data } = await api.post("chat/", {
        conversation_id: selectedConvo?.id || null,
        text: userText,
      });
      setMessages((prev) => [...prev, ...(data.messages || [])]);
      if (!selectedConvo) {
        const newConvo = {
          id: data.conversation_id,
          title: "New Chat",
          updated_at: new Date().toISOString(),
        };
        setSelectedConvo(newConvo);
        loadConversations();
      } else {
        loadConversations();
      }
    } catch (err) {
      console.error("Chat error:", err);
      setError(err.response?.data || { error: "Failed to send message" });
    } finally {
      setLoading(false);
    }
  };

  const renameConvo = async (convoId) => {
    if (!newTitle.trim()) {
      setEditingTitle(null);
      return;
    }
    try {
      const { data } = await api.post(`conversations/${convoId}/rename/`, {
        title: newTitle,
      });
      setConversations((prev) =>
        prev.map((c) => (c.id === convoId ? data : c))
      );
      if (selectedConvo?.id === convoId) {
        setSelectedConvo(data);
      }
    } catch (err) {
      console.error("Rename failed:", err);
      setError(err.response?.data || { error: "Failed to rename conversation" });
    } finally {
      setEditingTitle(null);
      setNewTitle("");
    }
  };

  const deleteConvo = async (convoId) => {
    try {
      await api.delete(`conversations/${convoId}/`);
      setConversations((prev) => prev.filter((c) => c.id !== convoId));
      if (selectedConvo?.id === convoId) {
        setSelectedConvo(null);
        setMessages([]);
      }
    } catch (err) {
      console.error("Delete failed:", err);
      setError(err.response?.data || { error: "Failed to delete conversation" });
    }
  };

  // Group messages by response cycle
  const groupMessagesByResponse = (msgs) => {
    const groups = [];
    let currentGroup = [];
    
    for (const msg of msgs) {
      if (msg.sender === "user") {
        if (currentGroup.length > 0) {
          groups.push(currentGroup);
        }
        currentGroup = [msg];
      } else {
        currentGroup.push(msg);
      }
    }
    
    if (currentGroup.length > 0) {
      groups.push(currentGroup);
    }
    
    return groups;
  };

  // Render a group of messages (user query + AI response with thinking steps)
  const renderMessageGroup = (group) => {
    const userMsg = group.find(m => m.sender === "user");
    const agentMsgs = group.filter(m => m.sender === "agent");
    const toolCalls = group.filter(m => m.sender === "tool_call");
    const toolResults = group.filter(m => m.sender === "tool");
    
    const time = new Date(userMsg?.timestamp || userMsg?.created_at).toLocaleTimeString([], {
      hour: "2-digit",
      minute: "2-digit",
    });

    return (
      <div key={userMsg?.id || Math.random()}>
        {/* User message */}
        {userMsg && <UserMessage message={userMsg.text} time={time} />}
        
        {/* AI response container */}
        {(toolCalls.length > 0 || agentMsgs.length > 0) && (
          <div style={{ marginBottom: "20px" }}>
            {/* Thinking steps (Perplexity-style) */}
            {toolCalls.length > 0 && <ThinkingSteps messages={group} />}
            
            {/* Final AI response */}
            {agentMsgs.map((msg) => (
              <AIMessage key={msg.id} time={time}>
                {formatStockAnalysis(msg.text)}
              </AIMessage>
            ))}
          </div>
        )}
      </div>
    );
  };

  // Show login message if no user
  if (!user) {
    return (
      <div style={{
        display: "flex",
        alignItems: "center",
        justifyContent: "center",
        height: "100vh",
        backgroundColor: "#111827",
      }}>
        <p style={{ color: "#d1d5db", fontSize: "18px" }}>Please login to use the chatbot.</p>
      </div>
    );
  }

  const messageGroups = groupMessagesByResponse(messages);

  return (
    <div style={{
      display: "flex",
      height: "100vh",
      width: "100vw",
      backgroundColor: "#111827",
      color: "white",
      overflow: "hidden",
      fontFamily: "-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif",
    }}>
      {/* --- Sidebar --- */}
      <div
        style={{
          flexShrink: 0,
          display: "flex",
          flexDirection: "column",
          backgroundColor: "#030712",
          borderRight: "1px solid #1f2937",
          transition: "all 0.3s ease",
          width: isSidebarOpen ? "280px" : "0px",
          position: "absolute",
          zIndex: 20,
          height: "100%",
          ...(window.innerWidth >= 768 ? {
            position: "relative",
            zIndex: 0,
            width: "280px",
          } : {})
        }}
      >
        <div style={{
          flexShrink: 0,
          padding: "20px",
          borderBottom: "1px solid #1f2937",
          display: "flex",
          justifyContent: "space-between",
          alignItems: "center",
        }}>
          <span style={{ fontSize: "24px", fontWeight: "bold", color: "white", letterSpacing: "-0.025em" }}>Signalist</span>
          <button
            onClick={() => setIsSidebarOpen(false)}
            style={{
              display: window.innerWidth >= 768 ? "none" : "block",
              color: "#9ca3af",
              background: "none",
              border: "none",
              cursor: "pointer",
              padding: "4px",
              borderRadius: "4px",
              transition: "color 0.2s",
            }}
            onMouseOver={(e) => e.target.style.color = "#f9fafb"}
            onMouseOut={(e) => e.target.style.color = "#9ca3af"}
          >
            <X style={{ width: "20px", height: "20px" }} />
          </button>
        </div>
        <div style={{ padding: "20px" }}>
          <button
            onClick={createNewConvo}
            style={{
              display: "flex",
              alignItems: "center",
              justifyContent: "center",
              width: "100%",
              backgroundColor: "#4f46e5",
              color: "white",
              padding: "12px 16px",
              borderRadius: "8px",
              transition: "all 0.2s ease",
              border: "none",
              cursor: "pointer",
              fontWeight: 500,
              boxShadow: "0 2px 4px rgba(79, 70, 229, 0.3)",
            }}
            onMouseOver={(e) => {
              e.target.style.backgroundColor = "#4338ca";
              e.target.style.transform = "translateY(-1px)";
              e.target.style.boxShadow = "0 4px 8px rgba(79, 70, 229, 0.4)";
            }}
            onMouseOut={(e) => {
              e.target.style.backgroundColor = "#4f46e5";
              e.target.style.transform = "translateY(0)";
              e.target.style.boxShadow = "0 2px 4px rgba(79, 70, 229, 0.3)";
            }}
          >
            <RefreshCcw style={{ width: "16px", height: "16px", marginRight: "8px" }} />
            New Chat
          </button>
        </div>
        <div style={{
          flexGrow: 1,
          overflowY: "auto",
          paddingRight: "8px",
          paddingLeft: "20px",
          display: "flex",
          flexDirection: "column",
          gap: "4px",
        }}>
          {conversations
            .sort((a, b) => new Date(b.updated_at) - new Date(a.updated_at))
            .map((convo) => (
              <div
                key={convo.id}
                style={{
                  position: "relative",
                  display: "flex",
                  alignItems: "center",
                  padding: "14px 16px",
                  borderRadius: "10px",
                  cursor: "pointer",
                  transition: "all 0.2s ease",
                  backgroundColor: selectedConvo?.id === convo.id ? "rgba(31, 41, 55, 0.8)" : "transparent",
                  border: selectedConvo?.id === convo.id ? "1px solid #4f46e5" : "none",
                }}
                onMouseOver={(e) => {
                  if (selectedConvo?.id !== convo.id) {
                    e.currentTarget.style.backgroundColor = "rgba(31, 41, 55, 0.6)";
                    e.currentTarget.style.transform = "translateX(4px)";
                  }
                }}
                onMouseOut={(e) => {
                  if (selectedConvo?.id !== convo.id) {
                    e.currentTarget.style.backgroundColor = "transparent";
                    e.currentTarget.style.transform = "translateX(0)";
                  }
                }}
                onClick={() => loadMessages(convo)}
              >
                <MessageSquare style={{ width: "16px", height: "16px", marginRight: "12px", flexShrink: 0, color: "#9ca3af" }} />
                <div style={{ flex: 1, minWidth: 0 }}>
                  {editingTitle === convo.id ? (
                    <input
                      type="text"
                      value={newTitle}
                      onChange={(e) => setNewTitle(e.target.value)}
                      onBlur={() => renameConvo(convo.id)}
                      onKeyPress={(e) =>
                        e.key === "Enter" && renameConvo(convo.id)
                      }
                      style={{
                        fontSize: "14px",
                        backgroundColor: "#374151",
                        color: "white",
                        padding: "6px 8px",
                        borderRadius: "6px",
                        width: "100%",
                        border: "1px solid #4b5563",
                        outline: "none",
                      }}
                      autoFocus
                      onClick={(e) => e.stopPropagation()}
                    />
                  ) : (
                    <span style={{
                      fontSize: "14px",
                      fontWeight: 500,
                      color: "#f9fafb",
                      overflow: "hidden",
                      textOverflow: "ellipsis",
                      whiteSpace: "nowrap",
                      display: "block",
                    }}>
                      {convo.title}
                    </span>
                  )}
                  <span style={{ fontSize: "12px", color: "#6b7280", display: "block" }}>
                    {new Date(convo.updated_at).toLocaleDateString()}
                  </span>
                </div>
                <div style={{
                  position: "absolute",
                  right: "12px",
                  display: "flex",
                  opacity: 0,
                  transition: "opacity 0.2s ease",
                }}
                onMouseOver={(e) => e.currentTarget.style.opacity = 1}
                onMouseOut={(e) => e.currentTarget.style.opacity = 0}
                >
                  <button
                    onClick={(e) => {
                      e.stopPropagation();
                      setEditingTitle(convo.id);
                      setNewTitle(convo.title);
                    }}
                    style={{
                      padding: "6px",
                      color: "#9ca3af",
                      background: "none",
                      border: "none",
                      cursor: "pointer",
                      borderRadius: "4px",
                      transition: "color 0.2s",
                    }}
                    onMouseOver={(e) => e.currentTarget.style.color = "#a5b4fc"}
                    onMouseOut={(e) => e.currentTarget.style.color = "#9ca3af"}
                  >
                    <Edit2 style={{ width: "14px", height: "14px" }} />
                  </button>
                  <button
                    onClick={(e) => {
                      e.stopPropagation();
                      deleteConvo(convo.id);
                    }}
                    style={{
                      padding: "6px",
                      color: "#9ca3af",
                      background: "none",
                      border: "none",
                      cursor: "pointer",
                      borderRadius: "4px",
                      transition: "color 0.2s",
                      marginLeft: "4px",
                    }}
                    onMouseOver={(e) => e.currentTarget.style.color = "#ef4444"}
                    onMouseOut={(e) => e.currentTarget.style.color = "#9ca3af"}
                  >
                    <Trash2 style={{ width: "14px", height: "14px" }} />
                  </button>
                </div>
              </div>
            ))}
        </div>
        {error && (
          <div style={{ padding: "16px", borderTop: "1px solid #1f2937" }}>
            <pre style={{
              fontSize: "12px",
              color: "#f87171",
              overflow: "auto",
              margin: 0,
              backgroundColor: "#1f2937",
              padding: "12px",
              borderRadius: "6px",
            }}>
              {JSON.stringify(error, null, 2)}
            </pre>
          </div>
        )}
      </div>

      {/* --- Main Chat Area --- */}
      <div style={{
        flex: 1,
        display: "flex",
        flexDirection: "column",
        backgroundColor: "#111827",
        overflow: "hidden",
        position: "relative",
      }}>
        {/* Mobile menu button */}
        <button
          onClick={() => setIsSidebarOpen(true)}
          style={{
            display: window.innerWidth >= 768 ? "none" : "block",
            color: "#9ca3af",
            background: "none",
            border: "none",
            cursor: "pointer",
            padding: "16px",
            position: "absolute",
            top: "16px",
            left: "16px",
            zIndex: 10,
            borderRadius: "8px",
            transition: "all 0.2s",
          }}
          onMouseOver={(e) => {
            e.target.style.color = "#f9fafb";
            e.target.style.backgroundColor = "rgba(31, 41, 55, 0.5)";
          }}
          onMouseOut={(e) => {
            e.target.style.color = "#9ca3af";
            e.target.style.backgroundColor = "transparent";
          }}
        >
          <Menu style={{ width: "20px", height: "20px" }} />
        </button>

        {/* Messages */}
        <div style={{
          flex: 1,
          padding: window.innerWidth >= 768 ? "24px" : "16px",
          overflowY: "auto",
          display: "flex",
          flexDirection: "column",
          ...(window.innerWidth < 768 ? { paddingTop: "72px" } : { paddingTop: "24px" }),
          background: "linear-gradient(to bottom, #111827 0%, #0f172a 100%)",
        }}>
          <div style={{ maxWidth: "800px", margin: "0 auto", width: "100%" }}>
            {messages.length === 0 && !loading ? (
              <EmptyState />
            ) : (
              messageGroups.map((group, idx) => (
                <div key={idx}>{renderMessageGroup(group)}</div>
              ))
            )}
            {loading && (
              <div style={{ display: "flex", justifyContent: "center", padding: "24px 0" }}>
                <Loader2 style={{ width: "24px", height: "24px", color: "#9ca3af", animation: "spin 1s linear infinite" }} />
              </div>
            )}
            <div ref={messagesEndRef} />
          </div>
        </div>

        {/* Input */}
        <div style={{
          flexShrink: 0,
          padding: "20px 24px",
          borderTop: "1px solid #1f2937",
          backgroundColor: "#111827",
          position: "sticky",
          bottom: 0,
          zIndex: 5,
        }}>
          <div style={{
            maxWidth: "800px",
            margin: "0 auto",
            display: "flex",
            alignItems: "end",
            backgroundColor: "#1f2937",
            borderRadius: "24px",
            boxShadow: "0 4px 12px rgba(0, 0, 0, 0.2), inset 0 1px 0 rgba(255, 255, 255, 0.05)",
            border: "1px solid rgba(55, 65, 81, 0.6)",
            overflow: "hidden",
            transition: "box-shadow 0.2s",
          }}
          onMouseOver={(e) => e.currentTarget.style.boxShadow = "0 6px 16px rgba(0, 0, 0, 0.3), inset 0 1px 0 rgba(255, 255, 255, 0.05)"}
          onMouseOut={(e) => e.currentTarget.style.boxShadow = "0 4px 12px rgba(0, 0, 0, 0.2), inset 0 1px 0 rgba(255, 255, 255, 0.05)"}
          >
            <textarea
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyPress={(e) =>
                e.key === "Enter" &&
                !e.shiftKey &&
                (e.preventDefault(), handleSend())
              }
              placeholder="Message Signalist AI... (Shift+Enter for new line)"
              style={{
                flex: 1,
                backgroundColor: "transparent",
                color: "#f9fafb",
                padding: "16px",
                resize: "none",
                outline: "none",
                border: "none",
                borderRadius: "24px",
                minHeight: "20px",
                maxHeight: "120px",
                fontFamily: "inherit",
                fontSize: "14px",
                lineHeight: 1.4,
              }}
              disabled={loading}
            />
            <button
              onClick={handleSend}
              disabled={loading || !input.trim()}
              style={{
                backgroundColor: loading || !input.trim() ? "#4b5563" : "#4f46e5",
                color: "white",
                padding: "16px",
                borderTopRightRadius: "24px",
                borderBottomRightRadius: "24px",
                transition: "all 0.2s ease",
                border: "none",
                cursor: loading || !input.trim() ? "not-allowed" : "pointer",
                display: "flex",
                alignItems: "center",
                justifyContent: "center",
                minWidth: "48px",
                opacity: loading || !input.trim() ? 0.5 : 1,
              }}
              onMouseOver={(e) => {
                if (!loading && input.trim()) {
                  e.target.style.backgroundColor = "#4338ca";
                  e.target.style.transform = "scale(1.05)";
                }
              }}
              onMouseOut={(e) => {
                if (!loading && input.trim()) {
                  e.target.style.backgroundColor = "#4f46e5";
                  e.target.style.transform = "scale(1)";
                }
              }}
            >
              {loading ? (
                <Loader2 style={{ width: "18px", height: "18px", animation: "spin 1s linear infinite" }} />
              ) : (
                <Send style={{ width: "18px", height: "18px" }} />
              )}
            </button>
          </div>
          <p style={{
            fontSize: "12px",
            color: "#6b7280",
            textAlign: "center",
            marginTop: "12px",
            opacity: 0.7,
          }}>
            AI can make mistakes. Consider checking important information.
          </p>
        </div>
      </div>

      <style>{`
        @keyframes spin {
          from { transform: rotate(0deg); }
          to { transform: rotate(360deg); }
        }
        @keyframes slideInLeft {
          from { opacity: 0; transform: translateX(-20px); }
          to { opacity: 1; transform: translateX(0); }
        }
        @keyframes slideInRight {
          from { opacity: 0; transform: translateX(20px); }
          to { opacity: 1; transform: translateX(0); }
        }
        @keyframes fadeIn {
          from { opacity: 0; }
          to { opacity: 1; }
        }
      `}</style>
    </div>
  );
}

export default Chatbot;
