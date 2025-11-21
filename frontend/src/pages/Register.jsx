import { useState } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import { useAuth } from '../context/AuthContext.jsx';
import './Register.css';
import showcaseImg from '../images/Login2.jpg'; 

function Register() {
  const [userData, setUserData] = useState({
    email: '',
    username: '',
    password1: '',
    password2: '',
    is_trader: false,
  });
  const [error, setError] = useState('');
  const { register } = useAuth();
  const navigate = useNavigate();

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (userData.password1 !== userData.password2) {
      setError('Passwords do not match');
      return;
    }
    const result = await register({ ...userData, password: userData.password1 });
    if (result.success) {
      navigate('/');
    } else {
      setError(result.error);
    }
  };

  return (
    <div className="register-root">
      <div className="register-left">
        <div className="register-logo">Signalist</div>
        <div className="register-title">Create Your Account</div>
        <form className="register-form" onSubmit={handleSubmit}>
          {error && <p className="register-error">{error}</p>}
          <input
            type="email"
            placeholder="Enter your email"
            value={userData.email}
            onChange={(e) => setUserData({ ...userData, email: e.target.value })}
            className="register-input"
            required
          />
          <input
            type="text"
            placeholder="Choose a username"
            value={userData.username}
            onChange={(e) => setUserData({ ...userData, username: e.target.value })}
            className="register-input"
            required
          />
          <input
            type="password"
            placeholder="Enter a strong password"
            value={userData.password1}
            onChange={(e) => setUserData({ ...userData, password1: e.target.value })}
            className="register-input"
            required
          />
          <input
            type="password"
            placeholder="Confirm your password"
            value={userData.password2}
            onChange={(e) => setUserData({ ...userData, password2: e.target.value })}
            className="register-input"
            required
          />
          <label className="checkbox-label">
            <input
              type="checkbox"
              checked={userData.is_trader}
              onChange={(e) => setUserData({ ...userData, is_trader: e.target.checked })}
              className="checkbox-input"
            />
            <span className="checkbox-text">Register as Trader (unlocks trading features)</span>
          </label>
          <button type="submit" className="register-button">Sign up</button>
          <div className="register-login">
            Already have an account?{' '}
            <Link to="/login" className="register-link">
              Sign In
            </Link>
          </div>
        </form>
      </div>
      <div className="register-right">
        <div className="register-testimonial">
          <div className="register-quote">
            Signalist turned my watchlist into a winning list.<br />
            The alerts are spot-on, and I feel more confident making moves in the market.<br />
            <span className="register-user">— Ethan R.</span>
          </div>
        </div>
        <img src={showcaseImg} alt="Showcase UI" className="register-right-image" />
      </div>
    </div>
  );
}

export default Register;