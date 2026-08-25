import { Link } from 'react-router-dom'

export default function Home() {
  return (
    <div className="page home-page">
      <h1>Secure Fingerprint-Based Voting System</h1>
      <p className="subtitle">
        A biometric voting platform that uniquely identifies every voter by
        fingerprint, guaranteeing one person can vote only once — no ID
        fraud, no duplicate ballots.
      </p>
      <div className="home-actions">
        <Link to="/register" className="btn btn-primary">Register to Vote</Link>
        <Link to="/vote" className="btn btn-secondary">Cast Your Vote</Link>
        <Link to="/results" className="btn btn-outline">View Live Results</Link>
      </div>

      <div className="how-it-works">
        <h2>How it works</h2>
        <ol>
          <li><strong>Register</strong> — bring your ID card and scan your fingerprint once.</li>
          <li><strong>Verify</strong> — on election day, scan your fingerprint again to confirm your identity.</li>
          <li><strong>Vote</strong> — pick your candidate. The system blocks any second attempt automatically.</li>
        </ol>
      </div>
    </div>
  )
}
