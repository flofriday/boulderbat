import { reactErrorHandlers } from './instrument'
import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import './index.css'
import App from './App.tsx'

createRoot(document.getElementById('root')!, reactErrorHandlers).render(
  <StrictMode>
    <App />
  </StrictMode>,
)
