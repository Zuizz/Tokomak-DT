// Display logic only. No inference, filling, smoothing, normalization or resampling.
export function formatNumber(value, digits=5) {
  return typeof value==='number' && Number.isFinite(value) ? Number(value.toPrecision(digits)).toString() : 'Unavailable';
}
export function labelText(value) {return value===null || value===undefined ? 'Ground truth unavailable' : value===true ? 'Disruptive · historical label' : 'Non-disruptive · historical label';}
export function heatCellText(name,c){return name+' · '+c.status+' · '+formatNumber(c.start)+' to '+formatNumber(c.end)+' s · '+c.samples+' samples, '+c.finite+' finite, '+c.nonfinite+' nonfinite · finite range '+formatNumber(c.minimum)+' to '+formatNumber(c.maximum)+' · activity '+formatNumber(c.activity_range)+' · source indices ['+c.source_index_start+', '+c.source_index_stop+')';}
export function activityBand(value,maximum){return typeof value==='number'&&Number.isFinite(value)&&typeof maximum==='number'&&maximum>0?Math.min(4,Math.floor(value/maximum*4)):0;}
export function chartGeometry(samples) {
  if (!samples.length) return null;
  const real=samples.filter(s=>s.numeric_valid && typeof s.value==='number' && Number.isFinite(s.value));
  if (!real.length) return null;
  const xmin=samples[0].timestamp,xmax=samples.at(-1).timestamp;
  let ymin=Math.min(...real.map(s=>s.value)),ymax=Math.max(...real.map(s=>s.value));
  const low=ymin,high=ymax;
  const pad=ymin===ymax ? Math.max(Math.abs(ymin)*.05,1e-9) : (ymax-ymin)*.08;
  ymin-=pad;ymax+=pad;
  const x=t=>46+(t-xmin)/(xmax-xmin||1)*520,y=v=>210-(v-ymin)/(ymax-ymin)*185;
  let segments=[],segment=[];
  for(const s of samples){if(s.numeric_valid && typeof s.value==='number' && Number.isFinite(s.value)){segment.push([x(s.timestamp),y(s.value)]);}else if(segment.length){segments.push(segment);segment=[];}}
  if(segment.length)segments.push(segment);
  return {segments,xmin,xmax,low,high,yAxisMin:ymin,yAxisMax:ymax,finiteSamples:real.length};
}
