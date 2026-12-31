"use strict";
const $=id=>document.getElementById(id);
let config, generation=0, debounce, aborter;
const fmt=new Intl.NumberFormat("en-US",{maximumFractionDigits:2});
const metricIds=["records","average_pm25","average_aqi","min_pm25","max_pm25","high_aqi_hours"];
function opt(select,value,text){const o=document.createElement("option");o.value=value;o.textContent=text;select.append(o)}
function filterState(){return {start:$("start").value,end:$("end").value,season:$("season").value,pm_min:Number($("pmmin").value),pm_max:Number($("pmmax").value),bands:Array.from(document.querySelectorAll("#bands input:checked"),x=>x.value),search:$("search").value,metric:$("metric").value}}
function displayRange(){ $("minVal").textContent=fmt.format(Number($("pmmin").value));$("maxVal").textContent=fmt.format(Number($("pmmax").value));}
function reset(){const d=config.defaults; $("start").value=d.start;$("end").value=d.end;$("season").value=d.season;$("pmmin").value=d.pm_min;$("pmmax").value=d.pm_max;$("search").value="";$("metric").value=d.metric;document.querySelectorAll("#bands input").forEach(x=>x.checked=true);displayRange();schedule(0)}
function schedule(delay=300){clearTimeout(debounce); debounce=setTimeout(refresh,delay)}
async function refresh(){
  if(!config)return;const id=++generation; if(aborter)aborter.abort();aborter=new AbortController();
  document.body.classList.add("busy");$("status").textContent="Updating all charts…";document.querySelector(".status-bar").classList.remove("error");
  try {
    const response=await fetch("/api/dashboard",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(filterState()),signal:aborter.signal});
    const d=await response.json();if(id!==generation)return;if(!response.ok)throw Error(d.error||"Unable to load chart data");
    for(const key of metricIds){$(key).textContent=d.kpis[key]===null?"—":fmt.format(d.kpis[key])}
    for(const [name,b64] of Object.entries(d.charts))$(name).src="data:image/png;base64,"+b64;
    $("metricLabel").textContent="Selected metric: "+d.metric;
    $("status").textContent=d.empty?"No matching records — change filters or reset.":fmt.format(d.kpis.records)+" of "+fmt.format(d.total)+" hourly records";
  }catch(e){if(e.name==="AbortError")return;$("status").textContent=e.message;document.querySelector(".status-bar").classList.add("error")}
  finally{if(id===generation)document.body.classList.remove("busy")}
}
async function download(){
  try{const r=await fetch("/api/export",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(filterState())});
    if(!r.ok)throw Error("Could not export filtered records");
    const blob=await r.blob(),url=URL.createObjectURL(blob), a=document.createElement("a");a.href=url;a.download="lahore_filtered.csv";a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);
  }catch(e){$("status").textContent=e.message}
}
async function init(){
 try{
    const r=await fetch("/api/config");config=await r.json(); const d=config.defaults;
    for(const key of ["start","end"]){$(key).min=d.start;$(key).max=d.end}
    for(const key of ["pmmin","pmmax"]){$(key).min=d.pm_min;$(key).max=d.pm_max;$(key).step="any"}
    config.seasons.forEach(s=>opt($("season"),s,s));config.metrics.forEach(m=>opt($("metric"),m.id,m.label));
    for(const band of config.bands){const l=document.createElement("label"),i=document.createElement("input");i.type="checkbox";i.value=band;i.checked=true;l.append(i,document.createTextNode(band));$("bands").append(l);i.addEventListener("change",()=>schedule())}
    for(const key of ["start","end","season","metric"])$(key).addEventListener("change",()=>schedule());
    $("pmmin").addEventListener("input",()=>{if(Number($("pmmin").value)>Number($("pmmax").value))$("pmmax").value=$("pmmin").value;displayRange();schedule()});
    $("pmmax").addEventListener("input",()=>{if(Number($("pmmax").value)<Number($("pmmin").value))$("pmmin").value=$("pmmax").value;displayRange();schedule()});
    $("search").addEventListener("input",()=>schedule(450));$("reset").addEventListener("click",reset);$("export").addEventListener("click",download);reset();
 }catch(e){$("status").textContent="Dashboard could not start: "+e.message}
}
init();
