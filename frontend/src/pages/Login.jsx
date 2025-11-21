import { useState } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import { useAuth } from '../context/AuthContext.jsx';
import './Login.css';
import showcaseImg from '../images/Login2.jpg'; 

function Login() {
  const [credentials, setCredentials] = useState({ email: '', password: '' });
  const [error, setError] = useState('');
  const { login } = useAuth();
  const navigate = useNavigate();

  const handleSubmit = async (e) => {
    e.preventDefault();
    const result = await login(credentials);
    if (result.success) {
      navigate('/');
    } else {
      setError(result.error);
    }
  };

  return (
    <div className="login-root">
      <div className="login-left">
        <div className="login-logo">Signalist</div>
        <div className="login-title">Log In Your Account</div>
        <form className="login-form" onSubmit={handleSubmit}>
          {error && <p className="login-error">{error}</p>}
          <input
            type="email"
            placeholder="Enter your email"
            value={credentials.email}
            onChange={(e) => setCredentials({ ...credentials, email: e.target.value })}
            className="login-input"
            required
          />
          <input
            type="password"
            placeholder="Enter a strong password"
            value={credentials.password}
            onChange={(e) => setCredentials({ ...credentials, password: e.target.value })}
            className="login-input"
            required
          />
          <button type="submit" className="login-button">Log in</button>
          <div className="login-signup">
            Don&apos;t have an account?{' '}
            <Link to="/register" className="login-link">
              Sign Up
            </Link>
          </div>
        </form>
      </div>
      <div className="login-right">
        <div className="login-testimonial">
          <div className="login-quote">
            Signalist turned my watchlist into a winning list.<br />
            The alerts are spot-on, and I feel more confident making moves in the market.<br />
            <span className="login-user">— Ethan R.</span>
          </div>
        </div>
        <img src={showcaseImg} alt="Showcase UI" className="login-right-image" />
      </div>
    </div>
  );
}

export default Login;