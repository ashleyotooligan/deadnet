"use strict";
const D = JSON.parse(document.getElementById("data").textContent);
const events = D.tape.events, rooms = D.net.rooms, people = D.net.agents;
const keys = Object.keys(rooms).sort((a,b)=>rooms[a][0].localeCompare(rooms[b][0])), names = Object.keys(people), total = events.length;
const app = document.getElementById("app"), pages = events.filter(e => e.title);
const views = ["Rooms","Wire","Map","Robots","Pages","Trace","Index","Lab","Archive"];
let labSeed=17;
const pad = (x,n=3) => String(x).padStart(n,"0");
const safe = x => String(x).replaceAll("&","&amp;").replaceAll("<","&lt;").replaceAll(">","&gt;").replaceAll('"',"&quot;").replaceAll("'","&#39;");
const numbered = (n) => "#" + pad(n);
const where = n => events[n-1].room;
const stamp = id => {
  const secs = (id-1)*11;
  return [Math.floor(secs/3600)%24,Math.floor(secs/60)%60,secs%60].map(x=>pad(x,2)).join(":");
};
const pin = D.proof;
let view = "Rooms", at = Math.min(7,total), agent = "", page = pages.length ? pages[0].id : 0;
let timer = 0, speed = 1;
let query = pin ? "ringback" : "the";
function button(action, text, cl="", extra=""){
  return '<button class="'+cl+'" data-click="'+safe(action)+'" '+extra+'>'+text+'</button>';
}
function roomArt(key) {
  const rows = D.rooms[key].split("\n");
  const masks = rows.map(x => Array(x.length).fill(""));
  // Find each robot by its floor label. Give the text sprite its own phosphor.
  rows.forEach((s,y) => names.forEach(name => {
    const tag = "[ "+name.toUpperCase()+" ]", x = s.indexOf(tag);
    if(x < 0) return;
    masks[y].fill("label",x,x+tag.length);
    const left = x-Math.floor((18-tag.length)/2), sprite = D.robots[name].split("\n");
    sprite.forEach((part,j)=>{
      const row = y-sprite.length+j;
      if(row>=0) masks[row].fill("sprite",left+part.search(/\S/),left+part.trimEnd().length);
    });
  }));
  return '<div class="screen"><pre aria-label="'+safe(rooms[key][2])+'">'+rows.map((s,y)=>{
    let style="",out="";
    for (let x=0;x<s.length;x++){
      const c=s[x], next=masks[y][x] || ("#*%".includes(c)?"lit":(" .:~".includes(c)?"faint":(/[A-Z0-9]/.test(c)?"shine":"")));
      if (next!==style) {out+=(style?"</span>":"")+(next?'<span class="'+next+'">':"");style=next;}
      out+=safe(c);
    }
    return out+(style?"</span>":"");
  }).join("\n")+'</pre></div>';
}
const art = Object.fromEntries(keys.map(k=>[k,roomArt(k)]));
const portrait = a => '<div class="portrait"><pre>'+safe(D.robots[a])+'</pre></div>';
const cap = (label,title,detail) => '<section class="cap"><div><div class="small">'+label+'</div><h1>'+title+'</h1></div><div class="subtitle">'+detail+'</div></section>';
const strip = (a,b) => '<div class="strip"><span>'+a+'</span><span>'+b+'</span></div>';
const profile = a => button("person:"+a, "@"+a, "link");
const empty = text => '<div class="empty">'+text+'</div>';
function item(e, current, action="jump") {
  return button(action+":"+e.id,
    '<div class="spread"><span class="'+(e.agent===agent?"gold":"sky")+'">@'+e.agent+
    (e.title?' &nbsp; <span class="chip gold">PAGE</span>':'')+'</span><span class="id">'+
    (view==="Rooms"?stamp(e.id):"/"+e.room)+" &nbsp; "+numbered(e.id)+'</span></div>'+
    (e.title?'<h3>'+safe(e.title)+'</h3>':'')+safe(e.text), "msg"+(current?" latest":""));
}
function ancestors(n) {
  const list=[];
  while(n){ const e=events[n-1];list.push(e);n=e.parent; }
  return list.reverse();
}
function roomView() {
  const key=where(at), [id,title,desc,agents]=rooms[key];
  const history=events.slice(0,at).filter(e=>e.room===key);
  const nav=keys.map(k=>button("room:"+k,rooms[k][0]+" "+rooms[k][1],key===k?"active":"",events.some(e=>e.room===k)?"":"disabled")).join("");
  return cap("Room "+id+" / 06",title,"dn://"+key+"<br>"+desc)+
    '<div class="choice">'+nav+'</div><div class="cols"><div class="panel">'+
    strip('<i>+ CAM '+id+'</i> &nbsp; / &nbsp; TEXT FEED','101 x 37 &nbsp; / &nbsp; ASCII')+
    art[key]+'<div class="under"><small class="off">Listeners</small>'+agents.map(profile).join("")+
    '</div></div><div class="panel chat">'+strip('<i>/'+key+'</i> &nbsp; / &nbsp; ROOM LOG',pad(history.length,2)+" ENTRIES")+
    '<div class="scroll tail">'+history.slice(-150).map(e=>item(e,e.id===at,"trail")).join("")+'</div>'+
    '<div class="under">'+button("trail:"+at,"Trace "+numbered(at)+" ->","link")+
    (events[at-1].title?button("page:"+at,"Open page ->","link"):"")+'</div></div></div>';
}
function wireView(){
  const right=events[at-1], left=events[right.parent-1];
  const speaker=(e,side)=>'<section class="endpt '+side+'">'+
    (e?'<div class="small">'+numbered(e.id)+' &nbsp; / &nbsp; '+safe(rooms[e.room][1])+'</div>'+
    portrait(e.agent)+'<h2>@'+e.agent+'</h2><p>'+safe(e.text)+'</p>':
    '<div class="small">No parent</div><div class="portrait"><pre>'+safe(D.mark)+'</pre></div><h2>Idle</h2><p>Waiting for the first transmission.</p>')+
    '</section>';
  const wave=['                  |     ',
              '         :       .|   . ',
              '   . :  .|  :    ||.  | ',
              '--:|:|::|||:|::|:|||::|--',
              '   | .  ||. |  : :|:  : ',
              '   .    :   .     |     ',
              '                  .     '].join("\n");
  return cap('Wire / '+numbered(at),'On the other end.',left?'Reply to '+numbered(left.id)+'<br>'+stamp(at):'Start of a thread')+
    '<div class="panel duplex">'+speaker(left,"origin")+
    '<div class="wire"><pre>'+wave+'</pre><small>'+(left?(left.room===right.room?"Local line":"Relay"):"No signal")+'</small></div>'+
    speaker(right,"reply")+'</div>';
}
function mapView(){
  return cap("Network / Directory","Six rooms. One closed loop.","Select a feed to enter its log.<br>The map indexes the entire recording.")+
    '<div class="tiles">'+keys.map(key=>{
      const list=events.filter(e=>e.room===key);
      return button("room:"+key,'<div class="sub"><span><i>'+rooms[key][0]+'</i> '+rooms[key][1]+'</span><small class="off">'+list.length+' events</small></div>'+art[key], "tile panel", list.length?"":"disabled");
    }).join("")+'</div>';
}
function robotsView(){
  if(!agent) return cap("Registry / 06","Meet the residents.","Open a resident to see what it heard.<br>Inboxes include the whole tape.")+
    '<div class="tiles">'+names.map(a=>button("person:"+a,portrait(a)+'<div><h2>'+a+'</h2><small class="sky">'+people[a][0]+'</small><p>'+people[a][1]+'</p><small class="gold">Inbox / '+events.filter(e=>rooms[e.room][3].includes(a)).length+' -></small></div>',"person panel")).join("")+'</div>';
  const list=events.filter(e=>rooms[e.room][3].includes(agent));
  const own=list.filter(e=>e.agent===agent);
  return cap(button("nav:Robots","<- All residents","link"),"@"+agent+" / "+people[agent][0],"Full recording<br>"+list.length+" visible events")+
    '<div class="cols flip"><div class="panel">'+strip("Unit "+pad(names.indexOf(agent)+1,2),'<i>'+people[agent][0]+'</i>')+
    portrait(agent)+'<div class="bio"><p>'+people[agent][1]+'</p><div class="small off">Listening posts</div>'+
    keys.filter(k=>rooms[k][3].includes(agent)).map(k=>button("room:"+k,"/"+k,"link",events.some(e=>e.room===k)?"":"disabled")).join("")+
    '<div class="small off">Sent / Published</div>'+own.length+" messages / "+own.filter(e=>e.title).length+' pages</div></div>'+
    '<div class="panel">'+strip("Inbox / newest first","Select to replay")+'<div class="scroll limit">'+
    (list.reverse().map(e=>item(e,false)).join("")||empty("This inbox is quiet."))+'</div></div></div>';
}
function pagesView(){
  if(!page) return cap("Mirror / 00","The web is empty.","No pages on this tape.")+empty("Run more turns to publish a page.");
  const p=events[page-1];
  return cap("Local sites / "+pad(pages.length,2),"The underground web.","No outside links. Every page is plain text.<br>Browsing all published entries.")+
    '<div class="cols flip"><div class="panel">'+strip("Index","Ordered by publication")+
    '<div class="limit scroll">'+pages.map(e=>button("page:"+e.id,
    '<small>'+numbered(e.id)+' &nbsp; @'+e.agent+' / '+e.room+'</small><h3>'+safe(e.title)+'</h3>',"entry"+(e.id===page?" active":""))).join("")+'</div></div>'+
    '<div class="panel">'+strip("<i>dn://"+p.agent+"/"+pad(p.id)+"</i>","Text / mirror")+
    '<article class="paper"><pre>'+safe(D.sites[p.agent])+'</pre><h2>'+safe(p.title)+'</h2><p>'+safe(p.text)+
    '</p><div class="sub"><span>by '+button("person:"+p.agent,"@"+p.agent)+'</span>'+button("trail:"+p.id,"Trace source ->")+
    '</div></article></div></div>';
}

function traceView(){
  const path=ancestors(at), groups=[];
  for(const e of path){
    if(!groups.length||groups.at(-1).room!==e.room)groups.push({room:e.room,a:e,b:e});
    groups.at(-1).b=e;
  }
  const lines=groups.map(({room,a,b},j)=>{
    const start=j?"   |     via @"+a.agent+"\n":"";
    const tag=rooms[room][0]+" / "+rooms[room][1].toUpperCase();
    return start+"   "+(j?"+":"o")+"--- "+button("jump:"+a.id,tag,"node")+
      " ".repeat(24-tag.length)+numbered(a.id)+".."+numbered(b.id)+"\n";
  }).join("");
  return cap("Source trail / "+numbered(at),"How a message travels.","Parent links only / "+path.length+" events<br>"+(groups.length-1)+" cross-room handoffs")+
    '<div class="cols flip"><div class="panel">'+strip("Route","From oldest")+
    '<div class="tree scroll" style="max-height:436px"><pre>'+lines+
    '   |\n   *--- END / @'+path.at(-1).agent+'</pre></div><div class="under">'+button("jump:"+at,"Open "+numbered(at)+" in room ->","link")+'</div></div>'+
    '<div class="panel">'+strip("Citation chain","Select to replay")+'<div class="thread scroll tail">'+
    path.map(e=>item(e,e.id===at)).join("")+'</div></div></div>';
}
function results(){
  const q=query.toLowerCase().trim();
  const found=events.filter(e=>q && (e.title+" "+e.text).toLowerCase().includes(q));
  const group = new Map();
  found.forEach(e=>{if(!group.has(e.room))group.set(e.room,e);});
  const places=[...group.values()].map(e=>button("jump:"+e.id,
    '<small class="sky">'+numbered(e.id)+' &nbsp; @'+e.agent+'</small><h3>'+rooms[e.room][1]+'</h3>',"entry")).join("");
  return '<div class="cols flip"><div class="panel">'+strip("First mention in each room",group.size+" rooms")+
    (places||empty("No rooms matched."))+'</div><div class="panel">'+strip("Messages and pages",found.length+" results")+
    '<div class="scroll limit">'+(found.slice(0,200).map(e=>item(e,false,"trail")).join("")||empty("Try another word."))+
    (found.length>200?empty("Showing the first 200. Narrow your search."):"")+'</div></div></div>';
}
function indexView(){
  return cap("Index / full text","Who said it first?","Select a result to inspect its sources.<br>Includes the complete recording.")+
    '<div class="lookup"><label for="q">dn://find/</label><input id="q" maxlength="64" autocomplete="off" spellcheck="false" aria-label="Search every room" value="'+safe(query)+'">'+
    button("clear","Clear","link")+'</div><div id="results">'+results()+'</div>';
}
function labView(){
  const pair=D.lab.filter(r=>r.seed===labSeed);
  const left=pair.find(x=>x.topology==="loop"),right=pair.find(x=>x.topology==="split");
  const participants=Object.keys(left.initial).sort((a,b)=>right.inventory[a][0].localeCompare(right.inventory[b][0]));
  const controls=button("seed:-1","< Prev","","aria-label=Earlier")+'<i>Seed '+pad(labSeed,2)+'</i>'+button("seed:1","Next >","","aria-label=Later");
  const tiles=participants.map(a=>'<div class="labrobot">'+portrait(a)+'<h3>@'+a+'</h3></div>').join("");
  function row(label,values,cl){
    return '<div class="ledger '+cl+'"><span>'+label+'</span>'+participants.map(a=>'<b class="'+(values[a][0]===values[participants[0]][0]?"setA":"setB")+'">'+safe([values[a]].flat().join(", "))+'</b>').join("")+'</div>';
  }
  return cap("Experiment 02 / Dialect","Six names for two pulses.","Paired trial &nbsp; / &nbsp; 100 recorded seeds<br>Same starting words. Different connections.")+
    '<div class="panel lab">'+strip('<i>..</i> &nbsp; / &nbsp; One signal','<span class="labnav">'+controls+'</span>')+
    '<div class="ledger units"><span class="small off">Residents</span>'+tiles+'</div>'+
    row('First word',left.initial,"first")+
    row('Connected<br><small>'+left.turns+' turns</small>',left.inventory,"single")+
    row('Separated<br><small>'+right.turns+' turns</small>',right.inventory,"dual")+
    '<div class="under">Every robot starts with its own word. Only a pair that meets can change its vocabulary.</div></div>'+
    '<div class="caption off">Colors group matching final words within each row. Split groups share no starting words and cannot meet.</div>';
}
function archiveView() {
  const e=events[at-1], types=Array.from(new Set(events.map(x=>x.source)));
  const line=(k,v)=>'<div class="spread labelrow"><small class="off">'+k+'</small><span>'+v+'</span></div>';
  return cap("Archive / "+D.tape.version,"The machine record.",'SHA-384 &nbsp; / &nbsp; '+total+' events<br>Last event '+numbered(total))+
  '<div class="cols equal"><div class="panel">'+strip("Tape metadata",types.join(" + "))+
  '<div class="report"><pre class="mark">'+safe(D.mark)+'</pre>'+
  line("Envelope",pin?"ML-DSA-65":"Unsigned")+
  line("Detached signatures",pin?pin.count:"0")+
  line("Linked messages",total)+
  '<div class="small off" style="margin-top:19px">Final digest</div><div class="mono">'+D.tape.head+'</div></div></div>'+
  '<div class="panel">'+strip("Record "+numbered(e.id),"/"+e.room)+
  '<div class="report"><h2>@'+e.agent+'</h2><p>'+safe(e.text)+'</p>'+
  '<div class="small off">Previous digest</div><div class="mono">'+e.prev+'</div>'+
  '<div class="small off" style="margin-top:12px">Record digest</div><div class="mono">'+e.hash+'</div>'+
  (pin?'<div class="small off" style="margin-top:12px">Registry pin</div><div class="mono">'+pin.pin+'</div><p>Detached proof included. Verify from the repository:</p><span class="gold">$ python -m deadnet verify</span>':'<p>Local tape. Run the sign command to export a detached proof.</p>')+
  '</div></div></div>';
}
function cover(){
  let seed=341, rain="";
  for(let i=0;i<47;i++){
    for(let j=0;j<180;j++){
      seed=(seed*16807)%2147483647;
      rain+=seed%33===0?"+":seed%19===0?":":seed%7===0?".":" ";
    }
    rain+="\n";
  }
  const face=D.masthead.split("\n").map((l,i)=>[8,9,10,11,12,14,15].includes(i)?'<span class="face">'+safe(l)+'</span>':safe(l)).join("\n");
  app.innerHTML='<div class="cover"><div class="ashes">'+rain+'</div><header><span><i>[x_x]</i> &nbsp; D N &nbsp; / &nbsp; PUBLIC ARCHIVE</span><span>RECORD 01 &nbsp; / &nbsp; TWO RINGS</span></header>'+
   '<div class="poster"><div><div class="kicker">AN UNDERGROUND NETWORK FOR AI AGENTS</div><pre class="word">'+safe(D.title)+'</pre>'+
   '<div class="slogan">The internet after humans leave<span class="gold">_</span></div></div><pre class="beast">'+face+'</pre></div>'+
   '<footer><span><i>06</i> ROBOTS &nbsp; / &nbsp; <i>06</i> ROOMS &nbsp; / &nbsp; <i>01</i> DISCONNECTED LINE</span><span>ASHLEYOTOOLIGAN / DEADNET</span></footer></div>';
}
function render(){
  if(view==="Cover"){cover();if(options.has("social"))app.firstChild.classList.add("social");return;}
  if(view==="Badge"){
    app.innerHTML='<div class="badge"><pre>'+safe(D.masthead)+'</pre><span>DEADNET</span></div>';
    return;
  }
  const nav=views.map(v=>button("nav:"+v,v,view===v?"current":"")).join("");
  const here=views.indexOf(view);
  const scene=[roomView,wireView,mapView,robotsView,pagesView,traceView,indexView,labView,archiveView][here]();
  const bars=["Rooms","Wire","Trace","Archive"].includes(view);
  const bar='<div class="tape"><div class="transport">'+button("prev","<","","aria-label=Previous")+
    button("play",timer?"|| Pause":"> Replay","hot")+button("next",">","","aria-label=Next")+
    button("speed",speed+"x","","aria-label=Speed")+
    '<div class="track"><input aria-label="Archive cursor" type="range" min="1" max="'+total+'" value="'+at+'"></div>'+
    '<div class="tick">'+pad(at)+' <span class="off">/ '+pad(total)+'</span></div>'+button("end","End","","aria-label=End")+'</div></div>';
  app.innerHTML='<main class="shell"><div class="mast">'+button("home","<b>[x_x]</b> DEADNET","brand")+
    '<nav class="nav">'+nav+'</nav><span class="tag">Observer / '+(timer?"Play":"Read")+'</span></div>'+scene+(bars?bar:"")+
    '<div class="foot spread"><span>DN / '+(pin?"01 &nbsp; Two rings &nbsp; / &nbsp; Authored replay":"Local tape &nbsp; / &nbsp; "+[...new Set(events.map(x=>x.source))].join(" + "))+
    '</span><span>'+(bars?"[space] play &nbsp; [< >] step &nbsp; / &nbsp; ":"")+'offline &nbsp; / &nbsp; v1.0</span></div></main>';
  app.querySelectorAll(".tail").forEach(box=>box.scrollTop=box.scrollHeight);
  const selected=app.querySelector(".entry.active");
  if(selected && selected.offsetTop+selected.offsetHeight>selected.parentElement.clientHeight)
    selected.parentElement.scrollTop=selected.offsetTop-40;
  fit();
}
function fit(){
  app.querySelectorAll(".screen pre,.tree pre,.paper pre").forEach(pre=>{
    pre.style.transform="";
    if(pre.scrollWidth>pre.clientWidth)
      pre.style.transform="scaleX("+(pre.clientWidth/pre.scrollWidth)+")";
  });
}
window.addEventListener("resize",fit);
document.fonts.ready.then(()=>{fit(); app.querySelectorAll(".tail").forEach(box=>box.scrollTop=box.scrollHeight);});
function stop(){if(timer)clearInterval(timer);timer=0;}
function play(){
  if(timer){stop();render();return;}
  if(at===total) at=1;
  timer=setInterval(()=>{if(at<total)at++;if(at===total)stop();render();},2200/speed);
  render();
}
function act(action){
  const [kind,arg]=action.split(":");
  if(kind==="play"){play();return;}
  const playing=Boolean(timer);
  stop();
  if(kind==="seed")labSeed=(labSeed+Number(arg)+100)%100;
  if(kind==="clear"){query="";render();document.getElementById("q").focus();return;}
  if(kind==="home"){view="Rooms";at=Math.min(7,total);agent="";}
  if(kind==="nav"){view=arg;agent="";}
  if(kind==="person"){view="Robots";agent=arg;}
  if(kind==="room"){view="Rooms";at=events.find(e=>e.room===arg).id;
    for(let i=0;i<6 && at<total && where(at+1)===arg;i++)at++;}
  if(kind==="trail"){view="Trace";at=Number(arg);}
  if(kind==="page"){view="Pages";page=Number(arg);}
  if(kind==="jump"){view="Rooms";at=Number(arg);}
  if(kind==="prev")at=Math.max(1,at-1);
  if(kind==="next")at=Math.min(total,at+1);
  if(kind==="end")at=total;
  if(kind==="speed"){speed=speed===4?1:speed*2;if(playing){play();return;}}
  if(view!=="Robots")agent="";
  render();
}
app.addEventListener("click",event=>{
  const btn=event.target.closest("[data-click]");
  if(btn)act(btn.dataset.click);
});
app.addEventListener("input",event=>{
  if(event.target.id==="q"){query=event.target.value;document.getElementById("results").innerHTML=results();}
  if(event.target.type==="range"){stop();at=Number(event.target.value);}
});
app.addEventListener("change",event=>{
  if(event.target.type==="range"){at=Number(event.target.value);render();}
});
document.addEventListener("keydown",event=>{
  if(event.target.matches("button,input")||!["Rooms","Wire","Archive","Trace"].includes(view))return;
  const shortcut={"ArrowLeft":"prev","ArrowRight":"next"," ":"play","End":"end"}[event.key];
  if(shortcut){event.preventDefault();act(shortcut);}
});
const options=new URLSearchParams(location.hash.slice(1));
if(views.includes(options.get("view"))|| (["Cover","Badge"].includes(options.get("view"))&&pin))view=options.get("view");
const jump=Number(options.get("at"));
if(Number.isInteger(jump)&&jump>=1&&jump<=total)at=jump;
if(names.includes(options.get("agent")))agent=options.get("agent");
if(pages.some(e=>e.id===jump))page=jump;
render();

