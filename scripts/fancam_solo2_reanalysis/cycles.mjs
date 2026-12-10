// annchor_studio/index.html 의 movementCycles 를 그대로 떼어 와 세그먼트 CSV를 만든다 (웹앱 기본값).
import fs from 'fs';
const html=fs.readFileSync('/mnt/user-data/uploads/PycharmProjects/dana_new/annchor_studio/index.html','utf8');
const grab=(start,end)=>{const a=html.indexOf(start),b=html.indexOf(end,a+start.length);if(a<0||b<0)throw Error('missing '+start);return html.slice(a,b)};
const [inp,outp]=process.argv.slice(2); const D=JSON.parse(fs.readFileSync(inp,'utf8'));
const code=[grab('const koreanMovements','let cycleReady'),grab('const LABEL_LAG','function cycleOptions'),grab('function median','function renderCycles'),
 grab('const landmarkNames','function showAverages'),grab('const angleJoints','function segmentAngles'),grab('function csvCell','function downloadCsv')].join('\n');
const player={videoWidth:D.aspect,videoHeight:1}; let visibilityThreshold=.3;
const f=new Function('player','visibilityThreshold','samples',code+`
const options={start:1.1,stop:0.65,hold:0.15,min:0.20,gap:0.20,split:0.60,share:0.40,visibility:visibilityThreshold};
const segs=movementCycles(samples,player.videoWidth/player.videoHeight,options);
const H=['번호','움직임 묶음','반복 순서','반복 수','시작(초)','종료(초)','길이(초)','동작 후보','후보 비율(%)','후보 판정 프레임 수','최고 속도(몸통/초)','평균 속도(몸통/초)','판정','보류 사유','관절점 표본 수',...angleHeaders('평균 ')];
const lines=[H.map(csvCell).join(',')];
segs.forEach((s,i)=>{const inside=samples.filter(x=>x.time>=s.start&&x.time<s.end);
 const sums=angleJoints.map(()=>0),cnt=angleJoints.map(()=>0); let n=0;
 for(const x of inside){if(x.points.length)n++; jointAngles(x.points).forEach((a,j)=>{if(a!==null){sums[j]+=a;cnt[j]++}})}
 const name=koreanMovements.get(s.label)?s.label+' ('+koreanMovements.get(s.label)+')':s.label;
 lines.push([i+1,s.group,s.rep,s.reps,s.start.toFixed(3),s.end.toFixed(3),(s.end-s.start).toFixed(3),name,s.label==='미분류'?'':(s.share*100).toFixed(1),s.counted,s.peak.toFixed(3),s.mean.toFixed(3),s.issues.length?'보류':'판정',s.issues.join('; '),n,...sums.map((v,j)=>cnt[j]?(v/cnt[j]).toFixed(2):'')].map(csvCell).join(','))});
return [lines,segs];`);
const [lines,segs]=f(player,visibilityThreshold,D.samples);
fs.writeFileSync(outp,'﻿'+lines.join('\n'));
console.log(outp,'세그먼트',segs.length,'판정',segs.filter(s=>!s.issues.length).length);
