import { Routes, Route, Navigate } from 'react-router-dom';
import { useAuth } from './context/AuthContext.jsx';
import Layout from './pages/Layout.jsx';
import Home from './pages/Home.jsx';
import Login from './pages/Login.jsx';
import Register from './pages/Register.jsx';
import Chatbot from './pages/Chatbot.jsx';
import Trading from './pages/Trading.jsx';
import Analysis from './pages/Analysis.jsx';  // Add this import

function App() {
  const ProtectedRoute = ({ children }) => {
    const { user, loading } = useAuth();
    if (loading) return <div className="flex justify-center items-center h-64">Loading...</div>;
    return user ? children : <Navigate to="/login" replace />;
  };

  return (
    <div className="App">
      <Routes>
        <Route path="/" element={<Layout />}>
          <Route index element={<Home />} />
          <Route path="chatbot" element={<ProtectedRoute><Chatbot /></ProtectedRoute>} />
          <Route path="trading" element={<ProtectedRoute><Trading /></ProtectedRoute>} />
          <Route path="analysis" element={<ProtectedRoute><Analysis /></ProtectedRoute>} />  {/* Add this route */}
        </Route>
        <Route path="/login" element={<Login />} />
        <Route path="/register" element={<Register />} />
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </div>
  );
}

export default App;