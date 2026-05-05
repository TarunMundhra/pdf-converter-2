import React, { useState, useCallback } from 'react'
import { api } from '../api.js'
import { toast } from '../toast.js'
import ModeToggle from '../components/ModeToggle.jsx'
import FileDropzone from '../components/FileDropzone.jsx'
import ConversionResult from '../components/ConversionResult.jsx'

function ConvertPage() {
  const [mode, setMode] = useState('docx_to_pdf')
  const [file, setFile] = useState(null)
  const [fileId, setFileId] = useState(null)
  const [job, setJob] = useState(null)
  const [loading, setLoading] = useState(false)

  const [pageSize, setPageSize] = useState('A4')
  const [stripMeta, setStripMeta] = useState(false)
  const [startPage, setStartPage] = useState('')
  const [endPage, setEndPage] = useState('')

  const accept = mode === 'docx_to_pdf' ? '.docx' : '.pdf'

  const handleFile = useCallback(
    async (f) => {
      setFile(f)
      setJob(null)
      setLoading(true)
      try {
        const res = await api.uploadFile(f)
        setFileId(res.id)
        toast.success(`Uploaded ${f.name}`)
      } catch (err) {
        toast.error(err.message)
        setFile(null)
      } finally {
        setLoading(false)
      }
    },
    [mode]
  )

  const handleConvert = async () => {
    if (!fileId) return
    setLoading(true)
    try {
      let res
      if (mode === 'docx_to_pdf') {
        res = await api.convertDocxToPdf({
          file_id: fileId,
          page_size: pageSize,
          strip_metadata: stripMeta,
        })
      } else {
        const body = { file_id: fileId }
        if (startPage) body.start_page = parseInt(startPage, 10)
        if (endPage) body.end_page = parseInt(endPage, 10)
        res = await api.convertPdfToDocx(body)
      }
      setJob(res)
      if (res.warnings?.length > 0) {
        toast.warn(`Converted with ${res.warnings.length} warning(s)`)
      } else {
        toast.success('Conversion complete')
      }
    } catch (err) {
      toast.error(err.message)
    } finally {
      setLoading(false)
    }
  }

  const handleReset = () => {
    setFile(null)
    setFileId(null)
    setJob(null)
  }

  return (
    <div>
      <h1 className="page-title">Convert Document</h1>
      <div className="card">
        <ModeToggle mode={mode} onChange={(m) => { setMode(m); handleReset() }} />
        <FileDropzone
          accept={accept}
          onFile={handleFile}
          fileName={file?.name}
        />

        {mode === 'docx_to_pdf' && (
          <div className="form-row" style={{ marginTop: '1rem' }}>
            <div className="form-group">
              <label>Page Size</label>
              <select value={pageSize} onChange={(e) => setPageSize(e.target.value)}>
                <option value="A4">A4</option>
                <option value="Letter">Letter</option>
              </select>
            </div>
            <div className="form-group" style={{ display: 'flex', alignItems: 'center' }}>
              <label>
                <input
                  type="checkbox"
                  checked={stripMeta}
                  onChange={(e) => setStripMeta(e.target.checked)}
                  style={{ marginRight: '0.25rem' }}
                />
                Strip metadata
              </label>
            </div>
          </div>
        )}

        {mode === 'pdf_to_docx' && (
          <div className="form-row" style={{ marginTop: '1rem' }}>
            <div className="form-group">
              <label>Start Page</label>
              <input
                type="number"
                min={1}
                value={startPage}
                onChange={(e) => setStartPage(e.target.value)}
                placeholder="Optional"
              />
            </div>
            <div className="form-group">
              <label>End Page</label>
              <input
                type="number"
                min={1}
                value={endPage}
                onChange={(e) => setEndPage(e.target.value)}
                placeholder="Optional"
              />
            </div>
          </div>
        )}

        <div style={{ marginTop: '1rem' }}>
          <button
            className="btn btn-primary"
            onClick={handleConvert}
            disabled={!fileId || loading}
          >
            {loading ? 'Processing...' : 'Convert'}
          </button>
        </div>
      </div>

      {job && <ConversionResult job={job} onReset={handleReset} />}
    </div>
  )
}

export default ConvertPage
