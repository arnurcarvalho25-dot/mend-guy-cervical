// Rodar: node test/check.mjs  — confere a contagem de ciclos, o limite da câmera e os sinais dos eixos.
import {readFileSync} from 'fs';import assert from 'assert';
const src=readFileSync(new URL('../index.html',import.meta.url),'utf8');
const fn=n=>{const i=src.indexOf('function '+n+'(');assert(i>0,n);let d=0,j=src.indexOf('{',src.indexOf(')',i));for(;;j++){if(src[j]==='{')d++;if(src[j]==='}'&&--d===0)break}return src.slice(i,j+1)};
const line=n=>src.match(new RegExp('^const '+n+'=.*$','m'))[0];
const api=new Function(`const mean=a=>a.reduce((x,y)=>x+y,0)/a.length;${fn('freshDetector')}${fn('detectCycle')}${fn('reportEligible')}${fn('summarizeReps')}${line('clinical')}${line('peakText')}${line('meanText')}return {freshDetector,detectCycle,reportEligible,summarizeReps,clinical,peakText,meanText}`)();
const cycles=(amp,rest=0,hole)=>{const d=api.freshDetector();let n=0;for(let i=0;i<90;i++){const t=100+i*80,x=i<10?0:i<70?amp*Math.sin(Math.PI*(i-10)/60)+rest*(i>40):rest;
 if(hole&&Math.abs(x)>hole){d.limited=true;d.last=t;continue}
 const c=api.detectCycle(d,x,t,{t,x});if(c){n++;c.limited&&(n+=.5)}}return n};
assert.equal(cycles(20),1);assert.equal(cycles(-60),1);
assert.equal(cycles(4),0,'ruído não conta');
assert.equal(cycles(50,7),1,'voltar a 7° do neutro após 50° fecha o ciclo');
assert.equal(cycles(75,0,50),1.5,'rosto perdido no extremo conta como limite');
assert.deepEqual(api.clinical({rotation:10,tilt:5,flexion:3}),{rotation:-10,tilt:5,flexion:3});
const r=(peak,o={})=>({peak,gaps:0,warned:0,calibrationId:1,samples:Array(20).fill(0),...o});
assert.equal(api.reportEligible(r(30,{warned:2})),true);assert.equal(api.reportEligible(r(30,{warned:4})),false);
const q=api.summarizeReps([r(30),r(-50,{limited:true})]);assert.equal(api.meanText(q),'≥ 40.0°');
console.log('ok');
