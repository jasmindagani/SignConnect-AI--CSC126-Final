async function loadHistory(){
 const root=document.getElementById("history-list");root.textContent="Loading…";
 try{const res=await fetch("/api/history");const rows=await res.json();root.innerHTML="";
 if(!rows.length){root.textContent="No detections have been saved yet.";return;}
 rows.forEach(r=>{const row=document.createElement("div");row.className="history-row";
 const a=document.createElement("div");const strong=document.createElement("b");strong.textContent=r.filename;const sub=document.createElement("div");sub.className="history-dets";sub.textContent=r.source+" · "+r.created_at;a.append(strong,sub);
 const b=document.createElement("div");b.className="history-dets";b.textContent=r.detections.length?r.detections.map(d=>d.letter+" ("+d.confidence+"%)").join(", "):"No objects detected";
 row.append(a,b);if(r.output_url){const img=document.createElement("img");img.src=r.output_url;img.alt="Detection result";row.append(img);}root.append(row);});
 }catch(e){root.textContent="Could not load history.";}}
loadHistory();
