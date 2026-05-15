import { useState } from 'react';
import { useAuth } from '../contexts/AuthContext';
import { Link, useNavigate } from 'react-router-dom';

export default function Register() {
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [role, setRole] = useState('VIEWER');
  const [error, setError] = useState('');
  const { register } = useAuth();
  const navigate = useNavigate();

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    try {
      await register({ username, password, role });
      navigate('/login');
    } catch (err) {
      if (err.response?.data) {
        // Show validation errors (like weak password)
        setError(JSON.stringify(err.response.data));
      } else {
        setError('Registration failed.');
      }
    }
  };

  return (
    <div style={{ maxWidth: '400px', margin: '4rem auto' }} className="glass-panel animate-fade-in">
      <h2 style={{ marginBottom: '1.5rem', textAlign: 'center' }}>Create Account</h2>
      {error && <div style={{ color: 'var(--danger)', marginBottom: '1rem', fontSize: '0.9rem' }}>{error}</div>}
      <form onSubmit={handleSubmit} style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
        <input 
          type="text" 
          placeholder="Username" 
          className="glass-input"
          value={username} 
          onChange={(e) => setUsername(e.target.value)} 
          required 
        />
        <input 
          type="password" 
          placeholder="Password" 
          className="glass-input"
          value={password} 
          onChange={(e) => setPassword(e.target.value)} 
          required 
        />
        <select 
          className="glass-input"
          value={role}
          onChange={(e) => setRole(e.target.value)}
        >
          <option value="VIEWER" style={{color: 'black'}}>Viewer</option>
          <option value="EDITOR" style={{color: 'black'}}>Editor</option>
          <option value="ADMIN" style={{color: 'black'}}>Admin</option>
        </select>
        <button type="submit" className="btn btn-primary" style={{ marginTop: '1rem' }}>Register</button>
      </form>
      <p style={{ marginTop: '1.5rem', textAlign: 'center', color: 'var(--text-secondary)' }}>
        Already have an account? <Link to="/login" style={{ color: 'var(--primary)' }}>Login</Link>
      </p>
    </div>
  );
}
