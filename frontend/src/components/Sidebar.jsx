const items = [['dashboard','▦','Overview'],['classifier','◎','Classify message'],['inbox','✉','Gmail inbox'],['settings','⚙','Connections']]
export default function Sidebar({page,onNavigate}) {
 return <aside className="sidebar"><div className="brand"><span className="brand-icon">✓</span><div>MailGuard<small>ML SPAM DETECTOR</small></div></div><div className="nav-label">WORKSPACE</div><nav>{items.map(([id,icon,label])=><button key={id} className={page===id?'active':''} onClick={()=>onNavigate(id)} aria-current={page===id?'page':undefined}><span>{icon}</span>{label}</button>)}</nav><div className="side-note"><span className="dot"/> Local ML workspace<br/><small>TF-IDF · Naive Bayes</small></div></aside>
}
