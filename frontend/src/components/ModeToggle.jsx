import React from 'react'

function ModeToggle({ mode, onChange }) {
  return (
    <div className="mode-toggle">
      <button
        type="button"
        className={mode === 'docx_to_pdf' ? 'active' : ''}
        onClick={() => onChange('docx_to_pdf')}
      >
        DOCX &#8594; PDF
      </button>
      <button
        type="button"
        className={mode === 'pdf_to_docx' ? 'active' : ''}
        onClick={() => onChange('pdf_to_docx')}
      >
        PDF &#8594; DOCX
      </button>
    </div>
  )
}

export default ModeToggle
