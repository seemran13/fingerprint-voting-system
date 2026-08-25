import { useEffect, useState } from 'react'
import { getCandidates, addCandidate, deleteCandidate } from '../api.js'

export default function CandidateManager({ election }) {
  const [candidates, setCandidates] = useState([])
  const [form, setForm] = useState({ name: '', party: '', symbol: '' })
  const [photo, setPhoto] = useState(null)

  const load = () => getCandidates(election.id).then((res) => setCandidates(res.data))

  useEffect(() => { load() }, [election.id])

  const handleAdd = async (e) => {
    e.preventDefault()
    if (!photo) return
    const fd = new FormData()
    fd.append('election_id', election.id)
    fd.append('name', form.name)
    fd.append('party', form.party)
    fd.append('symbol', form.symbol)
    fd.append('photo', photo)
    await addCandidate(fd)
    setForm({ name: '', party: '', symbol: '' })
    setPhoto(null)
    load()
  }

  const handleDelete = async (id) => {
    await deleteCandidate(id)
    load()
  }

  return (
    <div className="candidate-manager">
      <h4>Candidates for "{election.title}"</h4>
      <ul className="candidate-list">
        {candidates.map((c) => (
          <li key={c.id}>
            {c.name} ({c.party}) — {c.vote_count} votes
            <button className="link-btn" onClick={() => handleDelete(c.id)}>Remove</button>
          </li>
        ))}
      </ul>

      <form className="inline-form" onSubmit={handleAdd}>
        <input placeholder="Name" value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })} required />
        <input placeholder="Party" value={form.party} onChange={(e) => setForm({ ...form, party: e.target.value })} />
        <input placeholder="Symbol" value={form.symbol} onChange={(e) => setForm({ ...form, symbol: e.target.value })} />
        <input type="file" accept="image/*" onChange={(e) => setPhoto(e.target.files[0])} required />
        <button className="btn btn-primary" type="submit">Add Candidate</button>
      </form>
    </div>
  )
}
