const $ = s => document.querySelector(s);
const form = $("#recordForm");
form.record_date.value = new Date().toISOString().slice(0,10);

async function refresh(){
 const [summary, records, recs] = await Promise.all([
  fetch("/api/summary").then(r=>r.json()),
  fetch("/api/records").then(r=>r.json()),
  fetch("/api/recommendations").then(r=>r.json())
 ]);
 $("#weight").textContent = summary.latest_weight ?? "--";
 $("#steps").textContent = summary.avg_steps.toLocaleString();
 $("#minutes").textContent = summary.avg_minutes;
 $("#bmi").textContent = recs.bmi ?? "--";
 $("#tips").innerHTML = recs.items.map(x=>`<li>${x}</li>`).join("");
 $("#history").innerHTML = records.slice(0,10).map(r=>`<tr><td>${r.record_date}</td><td>${r.weight}</td><td>${r.steps.toLocaleString()}</td><td>${r.exercise_minutes}</td><td>${r.calories}</td></tr>`).join("");
 const data = summary.records;
 const chart = echarts.init($("#trend"));
 chart.setOption({tooltip:{trigger:"axis"},legend:{data:["步数","运动时长"]},grid:{left:48,right:25,top:40,bottom:35},
 xAxis:{type:"category",data:data.map(x=>x.record_date.slice(5))},yAxis:[{type:"value",name:"步数"},{type:"value",name:"分钟"}],
 series:[{name:"步数",type:"line",smooth:true,data:data.map(x=>x.steps),areaStyle:{opacity:.08}},{name:"运动时长",type:"bar",yAxisIndex:1,data:data.map(x=>x.exercise_minutes),barWidth:18}]});
 window.addEventListener("resize",()=>chart.resize());
}
form.addEventListener("submit", async e=>{
 e.preventDefault();
 const data = Object.fromEntries(new FormData(form).entries());
 for (const k of ["weight","height","steps","exercise_minutes","calories"]) data[k] = Number(data[k] || 0);
 const res = await fetch("/api/records",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(data)});
 const body = await res.json();
 $("#formMsg").textContent = body.message || body.error;
 if(res.ok){form.reset();form.record_date.value=new Date().toISOString().slice(0,10);await refresh();}
});
refresh();
