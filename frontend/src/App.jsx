import {useCallback,useEffect,useRef,useState} from 'react'
import Dashboard from './pages/Dashboard'
import Classifier from './pages/Classifier'
import Inbox from './pages/Inbox'
import Settings from './pages/Settings'
import QuickActions from './components/QuickActions'
import {fetchEmails} from './services/api'
import './App.css'
import './responsive.css'
import './hide-header-pill.css'
export default function App(){
 const [page,setPage]=useState('dashboard'),[model,setModel]=useState('distilbert'),[emails,setEmails]=useState([]),[emailState,setEmailState]=useState({loading:true,error:''}),loaded=useRef(false)
 const loadEmails=useCallback(async(force=false)=>{if(loaded.current&&!force)return;loaded.current=true;setEmailState({loading:true,error:''});try{setEmails(await fetchEmails(model));setEmailState({loading:false,error:''})}catch(e){setEmailState({loading:false,error:e.message==='Failed to fetch'?'Cannot reach Flask. Check that it is running at http://localhost:5000.':e.message})}},[model])
 useEffect(()=>{loaded.current=false;loadEmails(true)},[model])
 useEffect(()=>{if(page!=='inbox')return;let stopped=false;let socket;let retry;const connect=()=>{if(stopped)return;const wsBase=import.meta.env.VITE_WS_URL||'ws://127.0.0.1:8765';socket=new WebSocket(`${wsBase}?model=${model}`);socket.onmessage=event=>{const data=JSON.parse(event.data);if(data.type!=='emails')return;setEmails(current=>{const ids=new Set(current.map(email=>email.id));return [...data.emails.filter(email=>!ids.has(email.id)),...current]})};socket.onclose=()=>{if(!stopped)retry=setTimeout(connect,3000)};socket.onerror=()=>socket.close()};connect();return()=>{stopped=true;clearTimeout(retry);socket?.close()}},[page,model])
 const modelName=model==='distilbert'?'DistilBERT':'Naive Bayes'
 return <div className="shell"><main><header className="app-header"><span>Personal workspace</span><label className="header-model">Model <select value={model} onChange={e=>setModel(e.target.value)}><option value="distilbert">DistilBERT</option><option value="naive_bayes">Naive Bayes</option></select></label><span className="header-tag">{modelName}</span></header><div className="content">{page==='dashboard'?<Dashboard emails={emails} emailState={emailState} onNavigate={setPage}/>:page==='classifier'?<Classifier model={model}/>:page==='inbox'?<Inbox emails={emails} emailState={emailState} onRefresh={()=>loadEmails(true)}/>:<Settings/>}</div><footer>MailGuard · Machine learning project</footer><QuickActions page={page} onNavigate={setPage}/></main></div>
}
