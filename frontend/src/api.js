const API_URL = import.meta.env.VITE_API_URL || ''

async function fetchJSON(path, opts = {}) {
  const res = await fetch(`${API_URL}${path}`, {
    ...opts,
    headers: {
      ...(opts.headers || {}),
    },
  })
  const data = await res.json().catch(() => null)
  if (!res.ok) {
    const detail = data?.detail || data?.message || `HTTP ${res.status}`
    throw Object.assign(new Error(detail), { status: res.status, code: data?.code || 'UNKNOWN' })
  }
  return data
}

export const api = {
  uploadFile: (file) => {
    const form = new FormData()
    form.append('file', file)
    return fetchJSON('/api/files/upload', { method: 'POST', body: form })
  },

  listFiles: () => fetchJSON('/api/files'),

  deleteFile: (fileId) => fetchJSON(`/api/files/${fileId}`, { method: 'DELETE' }),

  convertDocxToPdf: (body) =>
    fetchJSON('/api/convert/docx-to-pdf', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(body),
    }),

  convertPdfToDocx: (body) =>
    fetchJSON('/api/convert/pdf-to-docx', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(body),
    }),

  listJobs: (page = 1, limit = 20) =>
    fetchJSON(`/api/jobs?page=${page}&limit=${limit}`),

  getJob: (jobId) => fetchJSON(`/api/jobs/${jobId}`),

  downloadJob: (jobId) => `${API_URL}/api/jobs/${jobId}/download`,
}
