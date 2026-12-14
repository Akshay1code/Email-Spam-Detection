import {useState} from 'react'
import {FiBarChart2,FiCpu,FiInbox,FiSettings,FiZap} from 'react-icons/fi'

const actions=[
 {id:'dashboard',label:'Analytics overview',Icon:FiBarChart2},
 {id:'classifier',label:'Classify an email',Icon:FiCpu},
 {id:'inbox',label:'Gmail inbox',Icon:FiInbox},
 {id:'settings',label:'Connections & settings',Icon:FiSettings},
]

export default function QuickActions({page,onNavigate}){
 const [open,setOpen]=useState(false)
 const close=()=>setOpen(false)
 return <>
  {open&&<div className="quick-overlay" onClick={close}>
   <div className="quick-orbit" role="dialog" aria-modal="true" aria-label="Quick navigation" onClick={event=>event.stopPropagation()}>
    <div className="quick-orbit-ring" aria-hidden="true"/>
    <div className="quick-orbit-items">{actions.map(({id,label,Icon},index)=><button key={id} className={`quick-item quick-item-${index} ${page===id?'active':''}`} aria-label={label} onClick={()=>{onNavigate(id);close()}}><Icon/><span>{label}</span></button>)}</div>
    <button className="quick-action-toggle quick-action-close" aria-label="Close quick actions" onClick={close}><FiZap/></button>
   </div>
  </div>}
  {!open&&<div className="quick-actions"><button className="quick-action-toggle" aria-label="Open quick actions" aria-expanded="false" onClick={()=>setOpen(true)}><FiZap/></button></div>}
 </>
}
