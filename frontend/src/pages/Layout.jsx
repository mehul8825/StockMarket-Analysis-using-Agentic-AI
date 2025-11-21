import { useState } from 'react';
import { Link, Outlet, useLocation, useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext.jsx';
import './Layout.css';

function Layout({ children }) {
  const { user, logout, loading } = useAuth();
  const location = useLocation();
  const navigate = useNavigate();
  const [isMobileMenuOpen, setIsMobileMenuOpen] = useState(false);
  const [logoutLoading, setLogoutLoading] = useState(false);

  const handleLogout = async () => {
    try {
      setLogoutLoading(true);
      await logout();
      navigate('/login');
    } catch (error) {
      console.error('Logout failed:', error);
      navigate('/login');
    } finally {
      setLogoutLoading(false);
      setIsMobileMenuOpen(false);
    }
  };

  const isActiveRoute = (path) => {
    return location.pathname === path;
  };

  const toggleMobileMenu = () => {
    setIsMobileMenuOpen(!isMobileMenuOpen);
  };

  // Show loading spinner only during initial auth check
  if (loading) {
    return (
      <div className="layout-loading">
        <div className="loading-spinner-large"></div>
        <p>Loading...</p>
      </div>
    );
  }

  return (
    <div className="layout">
      {/* Navbar */}
      <nav className="navbar">
        <div className="nav-container">
          {/* Logo/Brand */}
          <div className="nav-brand">
            <Link to="/" className="brand-link">
              <span className="brand-icon">📈</span>
              <span className="brand-text">Signalist</span>
            </Link>
          </div>

          {/* Desktop Navigation */}
          <div className="nav-links">
            <Link 
              to="/" 
              className={`nav-link ${isActiveRoute('/') ? 'active' : ''}`}
            >
              <span className="nav-icon">🏠</span>
              Home
            </Link>
            <Link 
              to="/chatbot" 
              className={`nav-link ${isActiveRoute('/chatbot') ? 'active' : ''}`}
            >
              <span className="nav-icon">💬</span>
              AI Chat
            </Link>
            <Link 
              to="/analysis" 
              className={`nav-link ${isActiveRoute('/analysis') ? 'active' : ''}`}
            >
              <span className="nav-icon">📊</span>
              Analysis
            </Link>
          </div>

          {/* User Section */}
          <div className="nav-user">
            {user ? (
              <div className="user-section">
                <span className="user-email">{user.email}</span>
                <button 
                  onClick={handleLogout}
                  className="logout-btn"
                  disabled={logoutLoading}
                >
                  <span className="logout-icon">🚪</span>
                  {logoutLoading ? 'Logging out...' : 'Logout'}
                </button>
              </div>
            ) : (
              <div className="auth-links">
                <Link to="/login" className="auth-link login-link">
                  Login
                </Link>
                <Link to="/register" className="auth-link register-link">
                  Sign Up
                </Link>
              </div>
            )}
          </div>

          {/* Mobile Menu Button */}
          <button 
            className="mobile-menu-btn"
            onClick={toggleMobileMenu}
          >
            <span className={`menu-icon ${isMobileMenuOpen ? 'open' : ''}`}>
              <span></span>
              <span></span>
              <span></span>
            </span>
          </button>
        </div>

        {/* Mobile Menu */}
        <div className={`mobile-menu ${isMobileMenuOpen ? 'open' : ''}`}>
          <Link 
            to="/" 
            className={`mobile-nav-link ${isActiveRoute('/') ? 'active' : ''}`}
            onClick={() => setIsMobileMenuOpen(false)}
          >
            <span className="nav-icon">🏠</span>
            Home
          </Link>
          <Link 
            to="/chatbot" 
            className={`mobile-nav-link ${isActiveRoute('/chatbot') ? 'active' : ''}`}
            onClick={() => setIsMobileMenuOpen(false)}
          >
            <span className="nav-icon">💬</span>
            AI Chat
          </Link>
          <Link 
            to="/analysis" 
            className={`mobile-nav-link ${isActiveRoute('/analysis') ? 'active' : ''}`}
            onClick={() => setIsMobileMenuOpen(false)}
          >
            <span className="nav-icon">📊</span>
            Analysis
          </Link>
          
          {user ? (
            <div className="mobile-user-section">
              <div className="mobile-user-info">
                <span className="user-email">{user.email}</span>
              </div>
              <button 
                onClick={handleLogout}
                className="mobile-logout-btn"
                disabled={logoutLoading}
              >
                <span className="logout-icon">🚪</span>
                {logoutLoading ? 'Logging out...' : 'Logout'}
              </button>
            </div>
          ) : (
            <div className="mobile-auth-links">
              <Link 
                to="/login" 
                className="mobile-auth-link login-link"
                onClick={() => setIsMobileMenuOpen(false)}
              >
                Login
              </Link>
              <Link 
                to="/register" 
                className="mobile-auth-link register-link"
                onClick={() => setIsMobileMenuOpen(false)}
              >
                Sign Up
              </Link>
            </div>
          )}
        </div>
      </nav>

      {/* Main Content - This will now render properly */}
      <main className="main-content">
          <Outlet/>
      </main>

      {/* Footer */}
      <footer className="footer">
        <div className="footer-container">
          <div className="footer-content">
            <div className="footer-brand">
              <span className="brand-icon">📈</span>
              <span className="brand-text">Signalist</span>
            </div>
            <p className="footer-tagline">
              AI-powered stock analysis and insights for smarter investing
            </p>
            
            <div className="footer-links">
              <div className="footer-section">
                <h4>Platform</h4>
                <Link to="/" className="footer-link">Home</Link>
                <Link to="/analysis" className="footer-link">Analysis</Link>
                <Link to="/chatbot" className="footer-link">AI Assistant</Link>
              </div>
              
              <div className="footer-section">
                <h4>Support</h4>
                <a href="#" className="footer-link">Help Center</a>
                <a href="#" className="footer-link">Contact Us</a>
                <a href="#" className="footer-link">Feedback</a>
              </div>
              
              <div className="footer-section">
                <h4>Legal</h4>
                <a href="#" className="footer-link">Privacy Policy</a>
                <a href="#" className="footer-link">Terms of Service</a>
                <a href="#" className="footer-link">Disclaimer</a>
              </div>
            </div>
            
            <div className="footer-bottom">
              <div className="footer-copyright">
                © 2024 Signalist. All rights reserved.
              </div>
              <div className="footer-disclaimer">
                <p>
                  <strong>Disclaimer:</strong> Signalist provides AI-powered analysis for educational purposes only. 
                  Not financial advice. Always conduct your own research.
                </p>
              </div>
            </div>
          </div>
        </div>
      </footer>
    </div>
  );
}

export default Layout;