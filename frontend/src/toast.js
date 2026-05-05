const MAX_TOASTS = 3
const DEFAULT_DURATION = 4000

let container = null
const toasts = []

function ensureContainer() {
  if (!container) {
    container = document.createElement('div')
    container.style.cssText = `
      position: fixed;
      top: 0;
      left: 0;
      right: 0;
      z-index: 1000;
      display: flex;
      flex-direction: column;
      align-items: center;
      gap: 0.5rem;
      padding: 0.75rem;
      pointer-events: none;
    `
    document.body.appendChild(container)
  }
  return container
}

function removeToast(id) {
  const idx = toasts.findIndex((t) => t.id === id)
  if (idx === -1) return
  const toast = toasts[idx]
  if (toast.el && toast.el.parentNode) {
    toast.el.parentNode.removeChild(toast.el)
  }
  if (toast.timer) clearTimeout(toast.timer)
  toasts.splice(idx, 1)
}

function createToastEl(message, type) {
  const el = document.createElement('div')
  const colors = {
    success: 'hsl(142, 76%, 36%)',
    error: 'hsl(0, 72%, 51%)',
    warn: 'hsl(38, 92%, 50%)',
  }
  const bg = {
    success: 'hsl(142, 76%, 96%)',
    error: 'hsl(0, 72%, 96%)',
    warn: 'hsl(38, 92%, 96%)',
  }
  el.style.cssText = `
    background: ${bg[type]};
    color: ${colors[type]};
    border: 1px solid ${colors[type]};
    padding: 0.75rem 1rem;
    border-radius: var(--radius, 0.5rem);
    font-weight: 500;
    display: flex;
    align-items: center;
    gap: 0.5rem;
    pointer-events: auto;
    max-width: 600px;
    width: 100%;
    box-shadow: 0 4px 6px rgba(0,0,0,0.1);
  `
  el.textContent = message

  const closeBtn = document.createElement('button')
  closeBtn.textContent = '\u00d7'
  closeBtn.style.cssText = `
    margin-left: auto;
    background: none;
    border: none;
    color: inherit;
    font-size: 1.25rem;
    cursor: pointer;
    line-height: 1;
  `
  closeBtn.onclick = () => {
    const id = el.dataset.toastId
    if (id) removeToast(id)
  }
  el.appendChild(closeBtn)

  return el
}

function push(type, message, opts = {}) {
  const id = Math.random().toString(36).slice(2)
  const duration = opts.duration || DEFAULT_DURATION

  if (toasts.length >= MAX_TOASTS) {
    removeToast(toasts[0].id)
  }

  const el = createToastEl(message, type)
  el.dataset.toastId = id
  ensureContainer().appendChild(el)

  const timer = setTimeout(() => removeToast(id), duration)
  toasts.push({ id, el, timer })
}

export const toast = {
  success: (msg, opts) => push('success', msg, opts),
  error: (msg, opts) => push('error', msg, opts),
  warn: (msg, opts) => push('warn', msg, opts),
}
