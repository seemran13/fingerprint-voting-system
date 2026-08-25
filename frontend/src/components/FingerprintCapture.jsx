import { useRef, useState } from 'react'

/**
 * Reusable fingerprint capture widget.
 *
 * In a real deployment this would read from a USB fingerprint scanner SDK
 * (e.g. via a native bridge/WebUSB driver). For this project — and for
 * anyone cloning the repo without scanner hardware — it accepts an
 * uploaded fingerprint image (works great with the SOCOFing dataset used
 * in benchmark/benchmark.py), which is exactly what the backend's ORB
 * matcher consumes.
 */
export default function FingerprintCapture({ onCapture, label = 'Scan Fingerprint' }) {
  const inputRef = useRef(null)
  const [preview, setPreview] = useState(null)
  const [fileName, setFileName] = useState('')

  const handleChange = (e) => {
    const file = e.target.files[0]
    if (!file) return
    setFileName(file.name)
    setPreview(URL.createObjectURL(file))
    onCapture(file)
  }

  return (
    <div className="fingerprint-capture">
      <div
        className="scanner-box"
        onClick={() => inputRef.current.click()}
        role="button"
        tabIndex={0}
      >
        {preview ? (
          <img src={preview} alt="fingerprint preview" className="scanner-preview" />
        ) : (
          <div className="scanner-placeholder">
            <span className="scanner-icon">👆</span>
            <p>{label}</p>
            <small>Click to upload / capture a fingerprint image</small>
          </div>
        )}
      </div>
      <input
        ref={inputRef}
        type="file"
        accept="image/*"
        onChange={handleChange}
        style={{ display: 'none' }}
      />
      {fileName && <p className="file-name">Selected: {fileName}</p>}
    </div>
  )
}
