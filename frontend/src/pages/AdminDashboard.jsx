import { useEffect, useState } from 'react'
import {
  listAdminElections, createElection, toggleElection, listVoters, listAuditLogs,
} from '../api.js'
import CandidateManager from './CandidateManager.jsx'

const TABS = ['Elections', 'Voters', 'Audit Log']

export default function AdminDashboard() {
  const [tab, setTab] = useState('Elections')
  const [elections, setElections] = useState([])
  const [activeElection, setActiveElection] = useState(null)
  const [newTitle, setNewTitle] = useState('')
  const [newDesc, setNewDesc] = useState('')
  const [voters, setVoters] = useState([])
  const [logs, setLogs] = useState([])

  const loadElections = () => listAdminElections().then((res) => setElections(res.data))

  useEffect(() => { loadElections() }, [])
  useEffect(() => { if (tab === 'Voters') listVoters().then((res) => setVoters(res.data)) }, [tab])
  useEffect(() => { if (tab === 'Audit Log') listAuditLogs().then((res) => setLogs(res.data)) }, [tab])

  const handleCreate = async (e) => {
    e.preventDefault()
    await createElection({ title: newTitle, description: newDesc })
    setNewTitle('')
    setNewDesc('')
    loadElections()
  }

  const handleToggle = async (id) => {
    await toggleElection(id)
    loadElections()
  }

  return (
    <div className="page">
      <h1>Admin Dashboard</h1>

      <div className="tabs">
        {TABS.map((t) => (
          <button key={t} className={`tab ${tab === t ? 'active' : ''}`} onClick={() => setTab(t)}>{t}</button>
        ))}
      </div>

      {tab === 'Elections' && (
        <div>
          <form className="inline-form" onSubmit={handleCreate}>
            <input placeholder="Election title" value={newTitle} onChange={(e) => setNewTitle(e.target.value)} required />
            <input placeholder="Description" value={newDesc} onChange={(e) => setNewDesc(e.target.value)} />
            <button className="btn btn-primary" type="submit">Create Election</button>
          </form>

          <ul className="election-list">
            {elections.map((e) => (
              <li key={e.id}>
                <div>
                  <strong>{e.title}</strong> — {e.is_active ? 'Active' : 'Inactive'}
                  <button className="link-btn" onClick={() => handleToggle(e.id)}>
                    {e.is_active ? 'Deactivate' : 'Activate'}
                  </button>
                  <button className="link-btn" onClick={() => setActiveElection(e)}>Manage Candidates</button>
                </div>
              </li>
            ))}
          </ul>

          {activeElection && <CandidateManager election={activeElection} />}
        </div>
      )}

      {tab === 'Voters' && (
        <div>
          <p>{voters.length} registered voters</p>
          <table>
            <thead><tr><th>Name</th><th>ID Number</th><th>Age</th><th>Gender</th><th>Registered</th></tr></thead>
            <tbody>
              {voters.map((v) => (
                <tr key={v.id}>
                  <td>{v.full_name}</td><td>{v.voter_id_number}</td><td>{v.age}</td><td>{v.gender}</td>
                  <td>{new Date(v.registered_at).toLocaleString()}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      {tab === 'Audit Log' && (
        <ul className="audit-list">
          {logs.map((l) => (
            <li key={l.id}>
              <strong>{l.event_type}</strong> — {l.detail} <em>({new Date(l.created_at).toLocaleString()})</em>
            </li>
          ))}
        </ul>
      )}
    </div>
  )
}
