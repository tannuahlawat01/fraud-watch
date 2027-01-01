import { useEffect, useState } from 'react'

const css = `
  body { margin: 0; font-family: system-ui, sans-serif; }
  main { max-width: 1100px; margin: auto; padding: 16px; }
  .wrap { overflow-x: auto; }
  table { width: 100%; border-collapse: collapse; }
  th, td { padding: 8px; border-bottom: 1px solid #8884; text-align: left; }
  .high { color: #d32f2f; font-weight: bold; }
  .review { color: #b26a00; }
`

export default function App() {
  const [rows, setRows] = useState([])
  const [err, setErr] = useState('')

  useEffect(() => {
    const load = async () => {
      try {
        const res = await fetch('/alerts')
        if (!res.ok) throw new Error(`HTTP ${res.status}`)
        setRows(await res.json())
        setErr('')
      } catch (e) {
        setErr(e.message)
      }
    }
    load()
    const id = setInterval(load, 5000)
    return () => clearInterval(id)
  }, [])

  const high = rows.filter((r) => r.level === 'high')
  const rev = rows.filter((r) => r.level === 'review')

  return (
    <main>
      <style>{css}</style>
      <h1>fraud-watch</h1>
      <p>Latest {rows.length} alerts: {high.length} high, {rev.length} review</p>
      {err && <p className="high">Could not load alerts: {err}</p>}
      <div className="wrap">
        <table>
          <thead>
            <tr>
              <th>ID</th><th>Level</th><th>Type</th><th>Amount</th>
              <th>Receiver</th><th>Risk score</th><th>Why</th><th>Step</th>
            </tr>
          </thead>
          <tbody>
            {[...high, ...rev].map((r) => (
              <tr key={r.id}>
                <td>{r.id}</td>
                <td className={r.level}>{r.level}</td>
                <td>{r.type}</td>
                <td>{r.amount.toLocaleString('en-IN')}</td>
                <td>{r.name_dest}</td>
                <td>{r.risk.toFixed(4)}</td>
                <td>{r.why || '-'}</td>
                <td>{r.step}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </main>
  )
}