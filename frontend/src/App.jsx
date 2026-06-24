import React, { Suspense, lazy } from 'react'

const Home = lazy(() => import('./pages/Home'))

export default function App() {
  return (
    <Suspense fallback={<div style={{ padding: '20px', textAlign: 'center' }}><p>Loading...</p></div>}>
      <Home />
    </Suspense>
  )
}
