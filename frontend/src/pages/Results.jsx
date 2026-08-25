import { useEffect, useState } from 'react'
import { getActiveElections, getResults } from '../api.js'

export default function Results() {
  const [elections, setElections] = useState([])
  const [electionId, setElectionId] = useState(null)
  const [results, setResults] = useState(null)

  useEffect(() => {
    getActiveElections().then((res) => {
      setElections(res.data)
      if (res.data.length) setElectionId(res.data[0].id)
    })
  }, [])

  useEffect(() => {
    if (!electionId) return
    getResults(electionId).then((res) => setResults(res.data))
    const interval = setInterval(() => {
      getResults(electionId).then((res) => setResults(res.data))
    }, 5000)
    return () => clearInterval(interval)
  }, [electionId])

  return (
    <div className="page">
      <h1>Live Results</h1>
      <select value={electionId || ''} onChange={(e) => setElectionId(Number(e.target.value))}>
        {elections.map((e) => <option key={e.id} value={e.id}>{e.title}</option>)}
      </select>

      {results && (
        <div className="results-card">
          <h2>{results.title}</h2>
          <p>Total votes: <strong>{results.total_votes}</strong> · Turnout: <strong>{results.turnout_percentage}%</strong></p>
          <table>
            <thead>
              <tr><th>Candidate</th><th>Party</th><th>Votes</th><th>%</th></tr>
            </thead>
            <tbody>
              {results.results.map((r) => (
                <tr key={r.candidate_id}>
                  <td>{r.name}</td>
                  <td>{r.party}</td>
                  <td>{r.votes}</td>
                  <td>
                    <div className="bar-bg">
                      <div className="bar-fill" style={{ width: `${r.percentage}%` }} />
                    </div>
                    {r.percentage}%
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  )
}
