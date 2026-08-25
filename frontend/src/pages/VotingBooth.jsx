import { useEffect, useState } from 'react'
import FingerprintCapture from '../components/FingerprintCapture.jsx'
import CandidateCard from '../components/CandidateCard.jsx'
import { getActiveElections, getCandidates, identifyVoter, castVote } from '../api.js'

const STEP = { PICK_ELECTION: 0, SCAN: 1, CHOOSE: 2, DONE: 3 }

export default function VotingBooth() {
  const [step, setStep] = useState(STEP.PICK_ELECTION)
  const [elections, setElections] = useState([])
  const [electionId, setElectionId] = useState(null)
  const [candidates, setCandidates] = useState([])
  const [selectedCandidate, setSelectedCandidate] = useState(null)
  const [voter, setVoter] = useState(null)
  const [matchScore, setMatchScore] = useState(null)
  const [status, setStatus] = useState(null)
  const [loading, setLoading] = useState(false)

  useEffect(() => {
    getActiveElections().then((res) => setElections(res.data)).catch(() => {})
  }, [])

  const pickElection = async (id) => {
    setElectionId(id)
    const res = await getCandidates(id)
    setCandidates(res.data)
    setStep(STEP.SCAN)
  }

  const handleScan = async (file) => {
    setLoading(true)
    setStatus(null)
    try {
      const fd = new FormData()
      fd.append('election_id', electionId)
      fd.append('fingerprint', file)
      const res = await identifyVoter(fd)

      if (!res.data.matched) {
        setStatus({ type: 'error', message: res.data.message })
        return
      }
      if (res.data.already_voted) {
        setStatus({ type: 'error', message: res.data.message })
        return
      }
      setVoter({ id: res.data.voter_id, name: res.data.voter_name })
      setMatchScore(res.data.score)
      setStatus({ type: 'success', message: `Identity verified (match confidence ${(res.data.score * 100).toFixed(1)}%). Welcome, ${res.data.voter_name}.` })
      setStep(STEP.CHOOSE)
    } catch (err) {
      setStatus({ type: 'error', message: err.response?.data?.detail || 'Verification failed.' })
    } finally {
      setLoading(false)
    }
  }

  const submitVote = async () => {
    if (!selectedCandidate) return
    setLoading(true)
    try {
      await castVote({
        voter_id: voter.id,
        election_id: electionId,
        candidate_id: selectedCandidate.id,
        match_score: matchScore,
      })
      setStep(STEP.DONE)
    } catch (err) {
      setStatus({ type: 'error', message: err.response?.data?.detail || 'Could not cast vote.' })
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="page">
      <h1>Voting Booth</h1>

      {step === STEP.PICK_ELECTION && (
        <div className="form-card">
          <h3>Select an election</h3>
          {elections.length === 0 && <p>No active elections right now.</p>}
          {elections.map((e) => (
            <button key={e.id} className="btn btn-outline" style={{ display: 'block', marginBottom: 8 }}
              onClick={() => pickElection(e.id)}>
              {e.title}
            </button>
          ))}
        </div>
      )}

      {step === STEP.SCAN && (
        <div className="form-card">
          <h3>Verify your identity</h3>
          <FingerprintCapture label="Scan Fingerprint to Verify Identity" onCapture={handleScan} />
          {loading && <p>Verifying...</p>}
          {status && <p className={`status ${status.type}`}>{status.message}</p>}
        </div>
      )}

      {step === STEP.CHOOSE && (
        <div>
          {status && <p className={`status ${status.type}`}>{status.message}</p>}
          <h3>Choose your candidate</h3>
          <div className="candidate-grid">
            {candidates.map((c) => (
              <CandidateCard
                key={c.id}
                candidate={c}
                selected={selectedCandidate?.id === c.id}
                onSelect={setSelectedCandidate}
              />
            ))}
          </div>
          <button className="btn btn-primary" disabled={!selectedCandidate || loading} onClick={submitVote}>
            {loading ? 'Casting vote...' : 'Cast Vote'}
          </button>
        </div>
      )}

      {step === STEP.DONE && (
        <div className="form-card">
          <h2>✅ Vote recorded</h2>
          <p>Thank you, {voter.name}. Your vote has been securely cast and cannot be changed.</p>
        </div>
      )}
    </div>
  )
}
