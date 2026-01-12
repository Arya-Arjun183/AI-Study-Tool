import React, {useState, useEffect} from 'react'

const API_BASE = 'http://localhost:8000'

export default function App(){
  const [token, setToken] = useState(localStorage.getItem('token'))
  const [username, setUsername] = useState('')
  const [password, setPassword] = useState('')
  const [file, setFile] = useState(null)
  const [packs, setPacks] = useState([])
  const [loading, setLoading] = useState(false)

  useEffect(()=>{
    if(token) fetchPacks()
  }, [token])

  async function register(){
    const res = await fetch(`${API_BASE}/register?username=${encodeURIComponent(username)}&password=${encodeURIComponent(password)}`, {method:'POST'})
    if(res.ok) alert('Registered, now login')
    else alert('Registration failed')
  }

  async function login(){
    const fd = new URLSearchParams()
    fd.append('username', username)
    fd.append('password', password)
    fd.append('grant_type','')
    const res = await fetch(`${API_BASE}/token`, {method:'POST', headers:{'Content-Type':'application/x-www-form-urlencoded'}, body: fd})
    if(res.ok){
      const data = await res.json()
      localStorage.setItem('token', data.access_token)
      setToken(data.access_token)
    } else {
      alert('Login failed')
    }
  }

  async function upload(){
    if(!file) return alert('Pick a file')
    setLoading(true)
    const fd = new FormData()
    fd.append('file', file)
    const res = await fetch(`${API_BASE}/upload`, {method:'POST', headers:{'Authorization': `Bearer ${token}`}, body: fd})
    setLoading(false)
    if(res.ok){
      const data = await res.json()
      alert('Study pack created')
      fetchPacks()
    } else {
      const txt = await res.text()
      alert('Upload failed: ' + txt)
    }
  }

  async function fetchPacks(){
    if(!token) return
    const res = await fetch(`${API_BASE}/study_packs`, {headers: {'Authorization': `Bearer ${token}`}})
    if(res.ok){
      const data = await res.json()
      setPacks(data)
    }
  }

  function logout(){
    localStorage.removeItem('token')
    setToken(null)
  }

  return (
    <div className="container">
      <h1>Study Pack</h1>
      {!token ? (
        <div className="auth">
          <input placeholder="username" value={username} onChange={e=>setUsername(e.target.value)} />
          <input placeholder="password" type="password" value={password} onChange={e=>setPassword(e.target.value)} />
          <div className="row">
            <button onClick={login}>Sign in</button>
            <button onClick={register}>Register</button>
          </div>
        </div>
      ) : (
        <div>
          <div className="row">
            <input type="file" onChange={e=>setFile(e.target.files[0])} />
            <button onClick={upload} disabled={loading}>{loading ? 'Processing...' : 'Upload'}</button>
            <button onClick={logout}>Logout</button>
          </div>

          <h2>Your Study Packs</h2>
          <div className="packs">
            {packs.map(p=> (
              <div key={p.id} className="pack">
                <div><strong>{p.original_filename}</strong></div>
                <div>{p.summary}</div>
                <pre>{p.questions}</pre>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  )
}
