const $=s=>document.querySelector(s),main=$('main'),nav=$('nav'),error=$('#error')
const esc=x=>String(x??'').replace(/[&<>"']/g,c=>'&#'+c.charCodeAt(0)+';')
const states=['Abierto','Asignado','En atención','Resuelto']
const tag=s=>'<span class="tag s'+states.indexOf(s)+'">'+esc(s)+'</span>'
const btn=(text,a,cls='alt')=>'<button type="button" class="'+cls+'" data-a="'+esc(a)+'">'+esc(text)+'</button>'
const date=x=>new Date(x).toLocaleString('es-MX')
let user,rows=[],agents=[],timer
async function api(path,method='GET',data){
 const r=await fetch('/api/'+path,{method,headers:{'Content-Type':'application/json',...(user?{Authorization:'Bearer '+user.token}:{})},body:JSON.stringify(data)})
 if(r.status===401&&user)login()
 const body=await r.json().catch(()=>({}))
 if(!r.ok)throw Error(body.detail||'Servicio no disponible. Intenta de nuevo.')
 return body
}
function login(reg=false){
 user=null;nav.innerHTML='';rows=[];agents=[]
 main.innerHTML=`<div class="grid"><section class="hero"><small>IPN · Soporte técnico</small><h1>Mesa de ayuda<br>de laboratorios</h1><p>Reporta una falla, sigue la atención por folio y consulta la solución en un solo lugar.</p></section>
 <section><h2>${reg?'Crear cuenta de solicitante':'Iniciar sesión'}</h2><form id="access">
 <label>Usuario<input name="name" required pattern="[a-z0-9_]{3,32}" placeholder="Ej. estudiante_01" autocomplete="username"></label><small>3 a 32 letras minúsculas, números o _</small>
 <label>Contraseña<input name="password" type="password" required minlength="10" maxlength="128" placeholder="Mínimo 10 caracteres" autocomplete="${reg?'new':'current'}-password"></label>
 <div class="row"><button>${reg?'Registrarme':'Entrar'}</button>${btn(reg?'Ya tengo cuenta':'Crear cuenta',reg?'login':'register','link')}</div></form></section></div>`
 $('#access').dataset.reg=reg
}
async function dashboard(){
 const u=user
 rows=await api('tickets/cases')
 if(!user)return
 const co=u.role==='coordinador', own=u.role==='solicitante'
 if(co)agents=await api('auth/agents')
 nav.innerHTML=esc(u.name)+' · '+u.role+btn('Tickets','home')+(own?btn('Avisos','inbox'):'')+btn('Salir','logout')
 const done=rows.filter(t=>t.status==='Resuelto').length
 main.innerHTML=`<div class="row"><h1>${co?'Supervisión':own?'Mis tickets':'Casos asignados'}</h1>${own?btn('+ Nuevo ticket','new',''):btn('Actualizar','home')}</div>
 <div class="stats">${['Total','Pendientes','Resueltos'].map((x,i)=>'<section><small>'+x+'</small><b>'+[rows.length,rows.length-done,done][i]+'</b></section>').join('')}</div>
 <section><div class="row"><input id="q" style="max-width:340px" placeholder="Buscar folio, título, lugar o agente" aria-label="Buscar"><select id="filter" aria-label="Estado"><option value="">Todos los estados</option>${states.map(s=>'<option>'+s+'</option>').join('')}</select></div>
 <div class="scroll"><table><thead><tr><th>Folio</th><th>Incidencia</th><th>Ubicación</th><th>Agente</th><th>Estado</th></tr></thead><tbody></tbody></table></div></section>`+
 (co?'<section><h2>Personal de soporte</h2>'+agents.map(a=>'<p class="row">'+esc(a.name)+' · '+rows.filter(t=>t.agent===a.name&&t.status!=='Resuelto').length+' pendientes '+btn(a.active?'Suspender':'Habilitar','toggle/'+a.name+'/'+!a.active)+'</p>').join('')+'</section>':'')
 $('#q').oninput=$('#filter').onchange=table;table()
}
function table(){
 $('tbody').innerHTML=rows.filter(t=>(!$('#filter').value||t.status===$('#filter').value)&&[t.title,t.folio,t.agent,t.location].join(' ').toLowerCase().includes($('#q').value.toLowerCase())).map(t=>'<tr><td>'+btn(t.folio,'case/'+t.folio,'link')+'</td><td>'+esc(t.title)+'</td><td>'+esc(t.location)+'</td><td>'+esc(t.agent||'Sin asignar')+'</td><td>'+tag(t.status)+'</td></tr>').join('')||'<tr><td colspan="5">No hay tickets para esta consulta.</td></tr>'
}
async function detail(f){
 const t=await api('tickets/cases/'+f)
 let action=''
 if(t.status!=='Resuelto'){
 if(user.role==='coordinador')action='<form id="assign"><label>Agente responsable <select name="agent" required>'+agents.filter(a=>a.active&&a.name!==t.agent).map(a=>'<option>'+esc(a.name)+'</option>').join('')+'</select></label><button>Asignar</button></form>'
 if(user.role==='agente')action=t.status==='Asignado'?btn('Tomar caso','take/'+f,''):'<form id="work"><label>Trabajo realizado o solución<textarea name="note" required minlength="5" maxlength="2000"></textarea></label><div class="row"><button value="avance" class="alt">Guardar avance</button><button value="resolver">Resolver</button></div></form>'
 }
 main.dataset.f=f
 main.innerHTML=btn('← Volver','home')+`<div class="grid"><section><div class="row"><small>${f}</small>${tag(t.status)}</div><h1>${esc(t.title)}</h1><p>${esc(t.description)}</p><p>Ubicación · ${esc(t.location)}<br>Solicitante · ${esc(t.owner)}<br>Agente · ${esc(t.agent||'Sin asignar')}</p>${t.solution?'<h2>Solución</h2><p>'+esc(t.solution)+'</p>':action}</section>
 <section><h2>Historial</h2>${t.history.map(h=>'<div class="event"><small>'+date(h.at)+' · '+esc(h.actor)+'</small><br>'+esc(h.previous?h.previous+' → ':'')+tag(h.status)+' '+esc(h.agent)+'<br>'+esc(h.note)+'</div>').join('')}</section></div>`
}
async function act(a){
 const [op,f,v]=a.split('/')
 if(op==='register'||op==='login')login(op==='register')
 if(op==='home')await dashboard()
 if(op==='logout'){await api('auth/session','DELETE');login()}
 if(op==='case')await detail(f)
 if(op==='take'){await api('tickets/cases/'+f,'PATCH',{action:'tomar'});await detail(f)}
 if(op==='toggle'){await api('auth/agents/'+f+'?active='+v,'PATCH');await dashboard()}
 if(op==='inbox'){
 const ns=await api('notifications/inbox')
 main.innerHTML='<section><div class="row"><h1>Avisos</h1>'+btn('Actualizar','inbox')+'</div>'+(ns.map(n=>'<p>Resuelto '+btn(n.folio,'case/'+n.folio,'link')+' · '+date(n.at)+'</p>').join('')||'Sin avisos por el momento.')+'</section>'
 }
 if(op==='new')main.innerHTML='<article><h1>Nuevo ticket</h1><form id="create"><label>Título<input name="title" required minlength="3" maxlength="100"></label><label>Ubicación<input name="location" required minlength="2" maxlength="80"></label><label>Descripción<textarea name="description" required minlength="5" maxlength="2000"></textarea></label><button>Enviar reporte</button></form></article>'
}
async function submit(form,b){
 const x=Object.fromEntries(new FormData(form))
 if(form.id==='access'){
 if(form.dataset.reg==='true')await api('auth/register','POST',x)
 user=await api('auth/login','POST',x);await dashboard()
 }else if(form.id==='create')await detail((await api('tickets/cases','POST',x)).folio)
 else{await api('tickets/cases/'+main.dataset.f,'PATCH',{...x,action:form.id==='assign'?'asignar':b.value});await detail(main.dataset.f)}
}
let busy=false
async function run(fn){
 if(busy)return
 busy=true;error.hidden=true;clearTimeout(timer)
 try{await fn()}catch(e){error.textContent=e.message;error.hidden=false;timer=setTimeout(()=>error.hidden=true,6000)}finally{busy=false}
}
document.onclick=e=>{if(e.target.dataset.a)run(()=>act(e.target.dataset.a))}
document.onsubmit=e=>{e.preventDefault();run(()=>submit(e.target,e.submitter))}
login()
