export default function CandidateCard({ candidate, selected, onSelect }) {
  return (
    <div
      className={`candidate-card ${selected ? 'selected' : ''}`}
      onClick={() => onSelect && onSelect(candidate)}
    >
      <img
        src={`/${candidate.photo_path}`}
        alt={candidate.name}
        className="candidate-photo"
        onError={(e) => { e.target.src = 'https://via.placeholder.com/120?text=Candidate' }}
      />
      <h4>{candidate.name}</h4>
      <p className="party">{candidate.party}</p>
      {candidate.symbol && <p className="symbol">Symbol: {candidate.symbol}</p>}
      {typeof candidate.votes === 'number' && (
        <p className="vote-count">{candidate.votes} votes ({candidate.percentage}%)</p>
      )}
    </div>
  )
}
