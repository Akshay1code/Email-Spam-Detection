const base = (import.meta.env.VITE_API_URL || 'http://localhost:5000').replace(/\/$/, '')
export async function predict(email, model='distilbert') {
  const response = await fetch(`${base}/predict`, {method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify({email, model})})
  const data = await response.json()
  if (!response.ok || data.success === false) throw new Error(data.message || 'Prediction failed.')
  const label = String(data.label ?? (data.prediction === 1 ? 'spam' : data.prediction === 0 ? 'ham' : '')).toLowerCase()
  if (!['spam','ham'].includes(label)) throw new Error('Unexpected prediction response.')
  return {...data, label}
}

export async function fetchEmails(model='distilbert') {
  const response = await fetch(`${base}/emails?model=${encodeURIComponent(model)}`)
  let data
  try { data = await response.json() } catch { throw new Error('The Flask server returned an invalid response.') }
  if (!response.ok || data.success === false) throw new Error(data.message || 'Could not fetch inbox messages.')
  if (!Array.isArray(data.emails)) throw new Error('Unexpected inbox response.')
  return data.emails.map(email => ({...email, prediction: Number(email.prediction), label: String(email.label ?? (Number(email.prediction) === 1 ? 'spam' : 'ham')).toLowerCase()}))
}
