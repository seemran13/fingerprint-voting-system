import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { adminLogin } from '../api.js'

export default function AdminLogin() {
  const [username, setUsername] = useState('')
  const [password, setPassword] = useState('')
  const [error, setError] = useState(null)
  const navigate = useNavigate()

  const handleSubmit = async (e) => {
    e.preventDefault()
    setError(null)
    try {
      const res = await adminLogin(username, password)
      localStorage.setItem('admin_token', res.data.access_token)
      navigate('/admin')
    } catch (err) {
      setError('Invalid admin credentials.')
    }
  }

  return (
    <div className="page">
      <h1>Admin Login</h1>
      <form className="form-card" onSubmit={handleSubmit}>
        <label>
          Username
          <input value={username} onChange={(e) => setUsername(e.target.value)} required />
        </label>
        <label>
          Password
          <input type="password" value={password} onChange={(e) => setPassword(e.target.value)} required />
        </label>
        <button className="btn btn-primary" type="submit">Login</button>
        {error && <p className="status error">{error}</p>}
      </form>
    </div>
  )
}
