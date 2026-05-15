import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom';
import { useAuth } from './contexts/AuthContext';
import Login from './pages/Login';
import Register from './pages/Register';
import Dashboard from './pages/Dashboard';

const PrivateRoute = ({ children }) => {
  const { user } = useAuth();
  return user ? children : <Navigate to="/login" />;
};

function App() {
  const { user, logout } = useAuth();

  return (
    <Router>
      {user && (
        <header className="header">
          <h2>Secure Notes</h2>
          <div style={{ display: 'flex', gap: '1rem', alignItems: 'center' }}>
            <span>{user.username} ({user.role})</span>
            <button className="btn btn-danger" onClick={logout}>Logout</button>
          </div>
        </header>
      )}
      <main className="container animate-fade-in">
        <Routes>
          <Route path="/login" element={!user ? <Login /> : <Navigate to="/" />} />
          <Route path="/register" element={!user ? <Register /> : <Navigate to="/" />} />
          <Route 
            path="/" 
            element={
              <PrivateRoute>
                <Dashboard />
              </PrivateRoute>
            } 
          />
        </Routes>
      </main>
    </Router>
  );
}

export default App;
