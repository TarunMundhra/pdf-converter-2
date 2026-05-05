import React, { useEffect, useState } from 'react'
import { api } from '../api.js'
import { toast } from '../toast.js'

function JobsPage() {
  const [jobs, setJobs] = useState([])
  const [loading, setLoading] = useState(false)

  const load = async () => {
    setLoading(true)
    try {
      const res = await api.listJobs()
      setJobs(res.items || res || [])
    } catch (err) {
      toast.error(err.message)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    load()
    const t = setInterval(load, 10000)
    return () => clearInterval(t)
  }, [])

  const warnCount = (j) => (j.warnings || []).length

  return (
    <div>
      <h1 className="page-title">Conversion History</h1>
      <div className="card">
        {jobs.length === 0 && !loading && (
          <div className="empty-state">No conversions yet.</div>
        )}
        {jobs.length > 0 && (
          <table className="jobs-table">
            <thead>
              <tr>
                <th>Type</th>
                <th>Status</th>
                <th>Date</th>
                <th>Warnings</th>
                <th></th>
              </tr>
            </thead>
            <tbody>
              {jobs.map((j) => (
                <tr key={j.id}>
                  <td>{j.type?.replace('_', ' ')}</td>
                  <td>
                    <span className={`badge badge-${j.status}`}>{j.status}</span>
                  </td>
                  <td>
                    {j.created_at
                      ? new Date(j.created_at).toLocaleString()
                      : '-'}
                  </td>
                  <td>
                    {warnCount(j) > 0 ? (
                      <span className="badge badge-warn">{warnCount(j)}</span>
                    ) : (
                      '-'
                    )}
                  </td>
                  <td>
                    {j.status === 'done' && j.output_stored_name && (
                      <a
                        className="btn btn-primary"
                        href={api.downloadJob(j.id)}
                        download={j.output_display_name || 'converted'}
                        style={{ padding: '0.25rem 0.5rem', fontSize: '0.75rem' }}
                      >
                        Download
                      </a>
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
        {loading && <div className="empty-state">Loading...</div>}
      </div>
    </div>
  )
}

export default JobsPage
