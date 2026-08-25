import { useState } from 'react'
import FingerprintCapture from '../components/FingerprintCapture.jsx'
import { registerVoter } from '../api.js'

export default function VoterRegister() {
  const [form, setForm] = useState({ full_name: '', voter_id_number: '', age: '', gender: '' })
  const [fingerprintFile, setFingerprintFile] = useState(null)
  const [status, setStatus] = useState(null)
  const [loading, setLoading] = useState(false)

  const handleChange = (e) => setForm({ ...form, [e.target.name]: e.target.value })

  const handleSubmit = async (e) => {
    e.preventDefault()
    if (!fingerprintFile) {
      setStatus({ type: 'error', message: 'Please capture a fingerprint first.' })
      return
    }
    setLoading(true)
    setStatus(null)
    try {
      const fd = new FormData()
      fd.append('full_name', form.full_name)
      fd.append('voter_id_number', form.voter_id_number)
      if (form.age) fd.append('age', form.age)
      if (form.gender) fd.append('gender', form.gender)
      fd.append('fingerprint', fingerprintFile)

      const res = await registerVoter(fd)
      setStatus({ type: 'success', message: res.data.message })
      setForm({ full_name: '', voter_id_number: '', age: '', gender: '' })
      setFingerprintFile(null)
    } catch (err) {
      setStatus({
        type: 'error',
        message: err.response?.data?.detail || 'Registration failed. Please try again.',
      })
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="page">
      <h1>Voter Registration</h1>
      <p>Bring your government ID card details and scan your fingerprint to register.</p>

      <form className="form-card" onSubmit={handleSubmit}>
        <label>
          Full Name
          <input name="full_name" value={form.full_name} onChange={handleChange} required />
        </label>
        <label>
          ID Card Number
          <input name="voter_id_number" value={form.voter_id_number} onChange={handleChange} required />
        </label>
        <div className="row">
          <label>
            Age
            <input name="age" type="number" min="18" value={form.age} onChange={handleChange} />
          </label>
          <label>
            Gender
            <select name="gender" value={form.gender} onChange={handleChange}>
              <option value="">Select</option>
              <option value="Male">Male</option>
              <option value="Female">Female</option>
              <option value="Other">Other</option>
            </select>
          </label>
        </div>

        <FingerprintCapture label="Scan Fingerprint to Enroll" onCapture={setFingerprintFile} />

        <button className="btn btn-primary" type="submit" disabled={loading}>
          {loading ? 'Registering...' : 'Register'}
        </button>

        {status && <p className={`status ${status.type}`}>{status.message}</p>}
      </form>
    </div>
  )
}
