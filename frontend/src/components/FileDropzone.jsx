import React, { useCallback, useRef, useState } from 'react'

function FileDropzone({ accept, onFile, fileName }) {
  const inputRef = useRef(null)
  const [drag, setDrag] = useState(false)

  const handleDrop = useCallback(
    (e) => {
      e.preventDefault()
      setDrag(false)
      const f = e.dataTransfer.files[0]
      if (f && (!accept || f.name.toLowerCase().endsWith(accept))) {
        onFile(f)
      }
    },
    [accept, onFile]
  )

  const handleChange = useCallback(
    (e) => {
      const f = e.target.files?.[0]
      if (f) onFile(f)
    },
    [onFile]
  )

  return (
    <div
      className={`dropzone ${drag ? 'dragover' : ''}`}
      onClick={() => inputRef.current?.click()}
      onDragOver={(e) => { e.preventDefault(); setDrag(true) }}
      onDragLeave={() => setDrag(false)}
      onDrop={handleDrop}
    >
      <input
        ref={inputRef}
        type="file"
        accept={accept}
        onChange={handleChange}
      />
      <div className="dropzone-label">
        {drag ? 'Drop file here' : 'Click or drag a file to upload'}
      </div>
      {fileName && <div className="file-name">{fileName}</div>}
    </div>
  )
}

export default FileDropzone
