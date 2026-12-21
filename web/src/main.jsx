import React,{useRef,useState} from 'react';
import {createRoot} from 'react-dom/client';
import deck from './fixtures.json';
import {allowedFixture,stationExamples,stations} from './stations.mjs';
import './style.css';
const pec=deck.families.find(x=>x.id==='E25').evidence.pec;
const known=JSON.stringify(pec);
function download(text,name){
 const url=URL.createObjectURL(new Blob([text+'\n'],{type:'application/json'}));
 const a=document.createElement('a');a.href=url;a.download=name;a.click();setTimeout(()=>URL.revokeObjectURL(url),100);
}
function Diagram({branch}){
 return <div className="diagram" aria-label="Relationship check stages">
  <div><span>01</span>Source</div><span aria-hidden="true">→</span><div><span>{String(branch+1).padStart(2,'0')}</span>{stations[branch][0]}</div><span aria-hidden="true">→</span><div><span>09</span>Evidence</div>
 </div>;
}
function App(){
 const [view,V]=useState(0),[pick,P]=useState(0),[importState,I]=useState('');const buttons=useRef([]);
 const rows=stationExamples(deck,view),r=rows[pick];
 function change(x){V(x);P(0);I('');}
 function key(e,i){
  let dest=null;if(e.key==='ArrowRight'||e.key==='ArrowDown')dest=(i+1)%9;
  if(e.key==='ArrowLeft'||e.key==='ArrowUp')dest=(i+8)%9;
  if(e.key==='Home')dest=0;if(e.key==='End')dest=8;
  if(dest!==null){e.preventDefault();change(dest);buttons.current[dest]?.focus();}
 }
 async function ingest(e){
   const file=e.target.files?.[0];
   if(!file)return;
   if(file.size>262144){I('Refused: file too large.');return;}
   try{I(allowedFixture(await file.text(),[known])?'Known PEC bytes matched. Open the Python verifier for a fresh check.':'Unknown or changed certificate. No proof was inferred.');}
   catch{I('The file could not be read.');}
 }
 return <main>
   <header><p className="eyebrow">PHI369 LABS · LOCAL RESEARCH INSTRUMENT</p><h1>ΦEquivalence <em>Observatory</em></h1>
     <p>Different representations. Preserved relationships. Verifiable truth.</p>
     <div className="notice">Offline exact fixtures · {deck.families.length} families · No live computation or authority</div>
   </header>
   <Diagram branch={view}/>
   <div className="split">
    <nav aria-label="Pillars">
     <div role="tablist" aria-label="Research stations" aria-orientation="vertical">
      {stations.map(([n],i)=><button key={n} type="button" role="tab" id={'tab-'+i} tabIndex={i===view?0:-1} aria-selected={i===view} aria-controls="station"
       ref={x=>buttons.current[i]=x} onClick={()=>change(i)} onKeyDown={e=>key(e,i)}><span>Φ{String(i+1).padStart(2,'0')}</span> {n}</button>)}
     </div>
    </nav>
    <section role="tabpanel" id="station" aria-labelledby={'tab-'+view} tabIndex={0}>
     <h2>{stations[view][0]}</h2><p>{stations[view][1]}</p>
     <label>Exact fixture <select value={pick} onChange={e=>P(Number(e.target.value))}>{rows.map((x,i)=><option key={x.id} value={i}>{x.id} · {x.label}</option>)}</select></label>
     <h3>{r.label}</h3><p><span className="pill">{r.classification.replaceAll('_',' ')}</span> {r.classification==='UNKNOWN_RETAINED'?'UNKNOWN preserved':'Fixture check passed'}</p>
     <pre aria-label="Fixture evidence">{JSON.stringify(r.evidence,null,2)}</pre>
     <button onClick={()=>download(JSON.stringify(r,null,2),r.id+'-fixture.json')}>Export fixture evidence</button>
     {view===8&&<div className="verify">
      <p>Known-file matching only. It isn’t a new proof check; the offline Python CLI recomputes supported claims.</p>
      <button onClick={()=>download(known,'sample.pec.json')}>Export known PEC</button>
      <label>Import known PEC <input type="file" accept=".json,application/json" onChange={ingest}/></label>
      <p role="status">{importState}</p>
     </div>}
    </section>
   </div>
   <footer>Different evidence classes stay separate. No unresolved conjecture solved by this tool.</footer>
 </main>;
}
createRoot(document.getElementById('root')).render(<App/>);
