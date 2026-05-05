import React from 'react'
import { api } from '../api.js'

function ConversionResult({ job, onReset }) {
  if (!job) return null

  const downloadUrl = api.downloadJob(job.id)

  return (
    <div className="result-card">
      <div className="row">
        <span className="label">Status</span>
        <span className={`badge badge-${job.status}`}>{job.status}</span>
      </div>
      {job.output_name && (
        <div className="row">
          <span className="label">Output</span>
          <span className="value">{job.output_name}</span>
        </div>
      )}
      {job.output_size_bytes != null && (
        <div className="row">
          <span className="label">Size</span>
          <span className="value">
            {(job.output_size_bytes / 1024).toFixed(1)} KB
          </span>
        </div>
      )}
      {job.warnings && job.warnings.length > 0 && (
        <div className="warnings">
          <strong>Warnings ({job.warnings.length})</strong>
          <ul>
            {job.warnings.map((w, i) => (
              <li key={i}>{w}</li>
            ))}
          </ul>
        </div>
      )}
      <div className="row" style={{ marginTop: '0.75rem' }}>
        <a
          className="btn btn-primary"
          href={downloadUrl}
          download={job.output_name || 'converted'}
        >
          Download
        </a>
        <button className="btn btn-ghost" onClick={onReset}>
          Convert Another
        </button>
      </div>
    </div>
  )
}

export default ConversionResult
