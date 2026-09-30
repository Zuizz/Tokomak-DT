import {formatNumber, heatCellText, activityBand} from '/view-model.mjs';
const $=id=>document.getElementById(id), ns='http://www.w3.org/2000/svg';
let requestApi,changePage,currentPage='dashboard',context=null,generation=0,lastHeatmap=null;
const node=(tag,value,cls)=>{const n=document.createElement(tag);n.textContent=value;if(cls)n.className=cls;return n;};
const empty=(title,reason)=>{const d=node('div','','empty');d.append(node('h3',title),node('p',reason));return d;};
function fields(target,rows){target.replaceChildren();for(const [name,value] of rows){target.append(node('dt',name),node('dd',value));}}
function cards(target,rows){target.replaceChildren();for(const [name,value] of rows){const d=node('div','','metric');d.append(node('small',name),node('strong',value));target.append(d);}}
const componentText={
  vessel:'Vacuum vessel: conceptual containment cross-section. Machine-specific dimensions and reconstructed geometry are unavailable.',
  plasma:'Plasma region: schematic boundary only. No validated temperature, equilibrium, density field or plasma-state estimator is available.',
  magnetic:'Magnetic field: illustrative closed contours only. These are not calculated field lines or a measurement-derived equilibrium.',
  diagnostics:'Diagnostics: select an actual source channel below or in the channel selector. Sensor positions and cross-machine physical mapping are unverified.'
};
export function clearMonitoring(message='Loading recorded state…'){
  generation++;context=null;lastHeatmap=null;$('hero-identity').textContent=message;
  $('twin-metrics').replaceChildren();$('hero-observations').replaceChildren();$('diagnostic-links').textContent=message;
  fields($('hero-risk'),[['Probability','Unavailable'],['Alarm state','Model unavailable'],['Ground truth','Loading / unavailable']]);
  for(const id of ['signal-heatmap','heatmap-traces','analytics-activity'])$(id).textContent=message;
  $('analytics-cards').replaceChildren();$('analytics-history').textContent=message;
  $('analytics-truth').textContent='Ground truth unavailable';$('heatmap-detail').textContent=message;
  $('analytics-cell-detail').textContent=message;
  $('previous-event').disabled=true;$('next-event').disabled=true;
}
export function setMonitoringPage(page){currentPage=page;$('twin-stage').hidden=!['dashboard','tokamak'].includes(page);renderContext();}
export function receiveMonitoring(frame,twin,params){
  context={frame,twin,params};
  $('twin-metrics').replaceChildren();
  for(const [title,rows]of [['Data quality',[['Selected channels',String(twin.data_quality.selected_channels)],['Available observations',String(twin.data_quality.available_channels)],['Missing selected channels',String(twin.data_quality.missing_channels.length)],['Nonfinite latest values',String(twin.data_quality.nonfinite_latest)],['Timestamp status',twin.data_quality.timestamp_status]]],['Model',[['Status',twin.model.status],['Version',twin.model.version??'Unavailable'],['Trained date',twin.model.trained_date??'Unavailable'],['Training machines',twin.model.training_machines?.join(', ')??'Unavailable'],['Feature count',formatNumber(twin.model.feature_count)]]],['Prediction',[['Risk',formatNumber(twin.disruption_risk.probability)],['Alarm',twin.alarm.level??'Model unavailable'],['Prediction timestamp',formatNumber(twin.disruption_risk.timestamp)]]],['Evaluation',[['F1',formatNumber(twin.evaluation.f1)],['Precision',formatNumber(twin.evaluation.precision)],['Recall',formatNumber(twin.evaluation.recall)],['ROC-AUC',formatNumber(twin.evaluation.roc_auc)],['False-positive rate',formatNumber(twin.evaluation.false_positive_rate)],['Warning time',formatNumber(twin.evaluation.warning_time)]]]]){const card=node('article','','state-card'),dl=document.createElement('dl');card.append(node('h3',title),dl);fields(dl,rows);$('twin-metrics').append(card);}
  $('twin-metrics').className='analysis-grid';$('hero-identity').textContent=frame.machine.toUpperCase()+' / '+frame.shot_id;
  fields($('hero-observations'),[['Native cursor',formatNumber(frame.cursor)+' s'],['Plasma state','Unavailable'],['Magnetic state','Unavailable'],['Samples available',twin.data_quality.available_channels+' / '+twin.data_quality.selected_channels+' selected'],['Nonfinite latest',String(twin.data_quality.nonfinite_latest)],['Physical validity','UNKNOWN']]);
  fields($('hero-risk'),[['Probability',formatNumber(frame.prediction.probability)],['Alarm state',twin.alarm.level??'Model unavailable'],['Prediction time','Unavailable'],['Ground truth',frame.ground_truth.is_disruptive===null?'Unavailable':'Source label available']]);
  $('diagnostic-links').replaceChildren();for(const name of Object.keys(frame.channels)){const sample=frame.channels[name].latest,b=node('button',name+' · '+formatNumber(sample?.value),'secondary');b.title='Original sample timestamp '+formatNumber(sample?.timestamp)+' s; stored units '+(frame.channels[name].unit??'UNKNOWN');b.onclick=()=>window.dispatchEvent(new CustomEvent('inspect-native-signal',{detail:name}));$('diagnostic-links').append(b);}
  $('previous-event').disabled=frame.native_range.start===null||frame.cursor<=frame.native_range.start;
  $('next-event').disabled=frame.native_range.end===null||frame.cursor>=frame.native_range.end;
  renderContext();
}
export async function adjacentEvent(direction){
  if(!context)return null;const saved=context;
  const {machine,shot_id,channel,at}=saved.params;
  const data=await requestApi('/api/events',{machine,shot_id,channel,at});
  return context===saved?data[direction]:null;
}
function heatmap(target,data){
  target.replaceChildren();const mode=$('heatmap-mode').value;
  for(const row of data.rows){
    const container=node('div','','heat-row'), label=node('div','','heat-label');
    label.append(node('strong',row.name),node('small',row.status==='REAL_DATA'?row.prefix_samples+' native samples · units '+(row.unit??'UNKNOWN'):row.status));container.append(label);
    if(!row.cells.length){container.append(node('p',row.status==='UNAVAILABLE'?'Signal unavailable':'No recorded sample at this cursor'));target.append(container);continue;}
    const strip=node('div','','heat-cells');
    const ranges=row.cells.map(c=>c.activity_range).filter(v=>typeof v==='number'&&Number.isFinite(v));
    const maximum=ranges.length?Math.max(...ranges):null;
    for(const cell of row.cells){
      const b=node('button','','heat-cell');b.dataset.status=cell.status;
      if(mode==='activity'&&cell.activity_range!==null)b.dataset.activity=String(activityBand(cell.activity_range,maximum));
      const description=heatCellText(row.name,cell);b.title=description;b.setAttribute('aria-label',description);
      b.onclick=()=>{target.querySelectorAll('[aria-pressed]').forEach(e=>e.removeAttribute('aria-pressed'));b.setAttribute('aria-pressed','true');$(target.id==='analytics-activity'?'analytics-cell-detail':'heatmap-detail').textContent=description;};strip.append(b);
    }
    const axis=node('div','','heat-axis');axis.append(node('span',formatNumber(row.native_start)+' s'),node('span',formatNumber(row.native_end)+' s · row-local interval'));
    container.append(strip,axis);target.append(container);
  }
}
async function renderContext(){
  const token=++generation;if(!context||!requestApi)return;
  const {machine,shot_id,channel,at}=context.params;
  try{
    if(currentPage==='heatmap'){
      $('signal-heatmap').textContent='Loading native bins…';$('heatmap-detail').textContent='Select a cell from the current prefix.';
      const data=await requestApi('/api/signal-heatmap',{machine,shot_id,channel,at,bins:32});if(token!==generation)return;
      lastHeatmap=data;heatmap($('signal-heatmap'),data);$('heatmap-method').textContent=data.time_basis+'. '+data.activity_definition+'. '+data.quality_definition+'. Activity shading, when selected, is scaled to the displayed row maximum only; not comparable between channels.';
      $('heatmap-traces').replaceChildren(...[...$('explorer-plots').children].map(n=>n.cloneNode(true)));
    }else if(currentPage==='analytics'){
      $('analytics-truth').textContent='Loading ground truth availability';$('analytics-cards').replaceChildren();$('analytics-history').textContent='Loading source metadata…';$('analytics-activity').textContent='Loading native bins…';$('analytics-cell-detail').textContent='Select a cell to inspect its original samples.';
      const data=await requestApi('/api/analytics',{machine,shot_id,channel,at});if(token!==generation)return;
      $('analytics-truth').textContent=data.ground_truth_availability;
      cards($('analytics-cards'),[['Approaching disruption?',formatNumber(data.approaching_disruption)],['First warning',formatNumber(data.first_warning)],['Warning lead time',formatNumber(data.warning_lead_time)],['Alarm count',formatNumber(data.alarm_count)],['True alarms',formatNumber(data.true_alarms)],['False alarms',formatNumber(data.false_alarms)]]);
      const g=data.ground_truth;$('analytics-history').textContent='Historical source IsDisrupt: '+(g.is_disruptive===null?'UNAVAILABLE':String(g.is_disruptive))+'. Source DownTime: '+formatNumber(g.source_downtime)+' ('+g.downtime_meaning+'). Event-to-signal alignment: '+g.event_to_signal_alignment+'. This metadata is not a prediction or approved timeline overlay.';
      heatmap($('analytics-activity'),data.signal_activity);
    }
  }catch(e){if(token!==generation)return;const id=currentPage==='analytics'?'analytics-activity':'signal-heatmap';$(id).textContent='Unavailable: '+e.message;}
}
function svg(tag,attrs={}){const e=document.createElementNS(ns,tag);for(const[k,v]of Object.entries(attrs))e.setAttribute(k,String(v));return e;}
function chartCard(title){const c=node('div','','comparison-card');c.append(node('h3',title));return c;}
function barChart(title,models,key){
  const card=chartCard(title), rows=models.filter(m=>typeof m.evaluation.metrics?.[key]==='number');
  if(!rows.length){card.append(node('p','Unavailable: no recorded '+title.toLowerCase()));return card;}
  const values=rows.map(m=>m.evaluation.metrics[key]),low=Math.min(0,...values),high=Math.max(0,...values),span=high-low||1,zero=190-low/span*210, graph=svg('svg',{viewBox:`0 0 520 ${40+rows.length*42}`,role:'img','aria-label':title+' from registered model artifacts'});
  graph.append(svg('line',{x1:zero,x2:zero,y1:10,y2:35+rows.length*42,stroke:'#536878'}));rows.forEach((m,i)=>{const v=m.evaluation.metrics[key], y=30+i*42;const t=svg('text',{x:5,y});t.textContent=m.model_name+' '+m.model_version;graph.append(t);graph.append(svg('rect',{x:Math.min(zero,190+(v-low)/span*210),y:y-12,width:Math.abs(v)/span*210,height:17,fill:'#78c8d7'}));const n=svg('text',{x:410,y});n.textContent=formatNumber(v)+' '+(m.evaluation.metric_units?.[key]??'');graph.append(n);});card.append(graph);return card;
}
function curveChart(title,models,key){
  const card=chartCard(title), rows=models.filter(m=>Array.isArray(m.evaluation[key])&&m.evaluation[key].length);
  if(!rows.length){card.append(node('p','Unavailable: no recorded curve'));return card;}
  const graph=svg('svg',{viewBox:'0 0 420 260',role:'img','aria-label':title+' from actual saved evaluation'});
  graph.append(svg('path',{d:'M40 15V225H405',stroke:'#6d8092',fill:'none'}));
  for(const [i,m]of rows.entries()){const points=m.evaluation[key].map(p=>[40+p[0]*360,225-p[1]*200].join(',')).join(' ');graph.append(svg('polyline',{points,stroke:['#78c8d7','#bda477','#a69fce'][i%3],fill:'none','stroke-width':1.5}));card.append(node('div',m.model_name+' '+m.model_version,'model-series'));}
  for(const[x,y,t]of [[38,245,'0'],[395,245,'1'],[15,25,'1']]){const label=svg('text',{x,y});label.textContent=t;graph.append(label);}card.append(graph,node('p',key==='roc_curve'?'x: false-positive rate · y: true-positive rate':'x: recall · y: precision'));return card;
}
function comparison(data){
  $('model-result-count').textContent=data.models.length+' registered results';const out=$('comparison-content');out.replaceChildren();
  if(!data.models.length){out.append(node('p','No scientifically validated models are registered. RF, logistic regression and gradient boosting are possible future families, not trained competitors.'));const grid=node('div','','comparison-grid');for(const title of ['Metric comparison','ROC comparison','Precision–recall comparison','Warning-time comparison','False-alarm comparison','Feature importance comparison'])grid.append(empty(title+' unavailable','Awaiting actual model artifacts and evaluation results.'));out.append(grid);return;}
  for(const[key,models]of Object.entries(data.comparison_groups)){out.append(node('h3','Evaluation group '+key));const grid=node('div','','comparison-grid');for(const metric of ['precision','recall','f1','roc_auc','pr_auc','false_positive_rate','warning_time','accumulated_warning_time','inference_latency'])grid.append(barChart(metric.replaceAll('_',' '),models,metric));grid.append(curveChart('ROC comparison',models,'roc_curve'),curveChart('Precision–recall comparison',models,'pr_curve'));out.append(grid);for(const m of models)out.append(node('p',m.model_name+' '+m.model_version+' · '+m.feature_set.length+' features · '+m.training_shots+' training shots · '+m.validation_shots+' validation shots'));}
}
function importance(data,target=$('importance-heatmap')){
  target.replaceChildren();const columns=data.columns.filter(c=>c.importance);
  if(!columns.length){target.append(empty('Feature importance unavailable','No validated model importance artifact. No invented cells or competitor columns.'));return;}
  const groups=new Map();for(const column of columns){const r=column.importance,key=r.method+' / '+r.scale+' / '+r.population_sha256;if(!groups.has(key))groups.set(key,[]);groups.get(key).push(column);}
  for(const [method,models]of groups){const card=chartCard('Feature importance · '+method),table=node('table','','importance-table'),header=node('tr','');header.append(node('th','Feature'));for(const m of models)header.append(node('th',m.model_name+' '+m.model_version));table.append(header);
    const names=[...new Set(models.flatMap(m=>m.importance.features))],maximum=Math.max(...models.flatMap(m=>m.importance.values.map(Math.abs)));
    for(const name of names){const row=node('tr','');row.append(node('td',name));for(const m of models){const index=m.importance.features.indexOf(name),value=index<0?null:m.importance.values[index],cell=node('td',formatNumber(value));if(value!==null)cell.dataset.activity=String(activityBand(Math.abs(value),maximum));row.append(cell);}table.append(row);}
    const scroller=node('div','','table-scroll');scroller.append(table);card.append(scroller,node('p','Cell shading encodes absolute magnitude on this group scale; signed recorded values are printed. Missing features remain unavailable.'));target.append(card);
  }
}
function riskHeatmap(data){
  const out=$('risk-heatmap');out.replaceChildren();
  if(data.status!=='REAL_PREDICTION'||!data.matrix||!data.provenance){out.append(node('h3','Prediction heat map unavailable until model is trained.'),node('p',data.reason??'No validated timestamped outputs'));return;}
  out.classList.remove('empty');out.append(node('p','Recorded prediction probability [0, 1]. Shading is probability magnitude, not an alarm threshold. Model '+data.model_version));
  for(const row of data.matrix.rows){const block=node('div','','heat-row');block.append(node('strong',row.label));const strip=node('div','','heat-cells');row.values.forEach((value,i)=>{const b=node('button','','heat-cell');b.textContent='';b.title='Prediction time '+row.timestamps[i]+' · probability '+formatNumber(value);b.setAttribute('aria-label',b.title);if(typeof value==='number'&&Number.isFinite(value)&&value>=0&&value<=1)b.dataset.activity=String(activityBand(value,1));strip.append(b);});block.append(strip);out.append(block);}
}
export async function initializeMonitoring(api,pageCallback){
  requestApi=api;changePage=pageCallback;$('inspect-alarm').onclick=()=>changePage('alarms');
  for(const button of document.querySelectorAll('[data-component]'))button.onclick=()=>{document.querySelectorAll('[data-component]').forEach(b=>b.setAttribute('aria-pressed',String(b===button)));$('twin-stage').className='twin-stage inspect-'+button.dataset.component;$('component-description').textContent=componentText[button.dataset.component];};
  function view(section){$('section-geometry').toggleAttribute('hidden',!section);$('toroidal-geometry').toggleAttribute('hidden',section);$('view-section').setAttribute('aria-pressed',String(section));$('view-cutaway').setAttribute('aria-pressed',String(!section));}
  $('view-section').onclick=()=>view(true);$('view-cutaway').onclick=()=>view(false);$('field-toggle').onchange=()=>{$('field-lines').toggleAttribute('hidden',!$('field-toggle').checked);};
  $('heatmap-mode').onchange=()=>{
    const legend=document.querySelector('.heat-legend');legend.replaceChildren();
    if($('heatmap-mode').value==='activity')legend.append(node('span','Low → high finite amplitude range within each row. Inspect counts for missingness; this is not risk.'));
    else for(const [label,cls]of [['Finite','finite-key'],['Mixed finite / nonfinite','mixed-key'],['Nonfinite','invalid-key'],['No recorded sample','']])legend.append(node('span',label,cls));
    if(lastHeatmap)heatmap($('signal-heatmap'),lastHeatmap);
  };
  const [alarms,models,risk,maps]=await Promise.all([api('/api/alarms'),api('/api/models/compare'),api('/api/risk-heatmap'),api('/api/model-heatmap')]);
  cards($('alarm-status'),[['Alarm status',alarms.status.replaceAll('_',' ')],['Level',alarms.level??'Unavailable'],['Probability',formatNumber(alarms.probability)],['Threshold',formatNumber(alarms.threshold)],['Model version',alarms.model_version??'Unavailable'],['Warning interval',formatNumber(alarms.warning_interval)]]);$('alarm-status').className='metric-grid';
  comparison(models);riskHeatmap(risk);importance(maps);if(models.models.length){const target=node('div','');$('comparison-content').append(target);importance(maps,target);}
}
