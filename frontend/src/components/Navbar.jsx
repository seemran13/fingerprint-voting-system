import { Link } from 'react-router-dom'

export default function Navbar() {
  const isAdmin = !!localStorage.getItem('admin_token')

  const logout = () => {
    localStorage.removeItem('admin_token')
    window.location.href = '/'
  }

  return (
    <nav className="navbar">
      <Link to="/" className="brand">🗳️ Fingerprint Voting System</Link>
      <div className="nav-links">
        <Link to="/register">Register</Link>
        <Link to="/vote">Vote</Link>
        <Link to="/results">Results</Link>
        {isAdmin ? (
          <>
            <Link to="/admin">Admin</Link>
            <button className="link-btn" onClick={logout}>Logout</button>
          </>
        ) : (
          <Link to="/admin/login">Admin Login</Link>
        )}
      </div>
    </nav>
  )
}
