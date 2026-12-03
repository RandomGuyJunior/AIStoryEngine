import test from 'node:test';
import assert from 'node:assert/strict';
import {StoryEngine} from '../src/engine.mjs';
import {demoState,demoRules} from '../src/demo-system.mjs';
const engine=()=>new StoryEngine(demoState(),demoRules);
const attack={id:'a',version:0,action:{actor:'player',kind:'attack'}};
test('threshold reaction executes automatically, once',()=>{
 const e=engine();const r=e.submit(attack);
 assert.equal(r.ok,true);assert.match(r.observations.join(' '),/veins darken/);
 const second=e.submit({...attack,id:'b',version:1});
 assert.equal(second.ok,true);assert.doesNotMatch(second.observations.join(' '),/veins darken/);
});
test('public outputs do not expose private mechanics',()=>{
 const e=engine();const output=JSON.stringify([e.observe(),e.cues(),e.submit(attack)]);
 assert.doesNotMatch(output,/heatResistance|awakened|amount|\bHP\b|Seismic|0\.85/);
});
test('arbitrary outcomes are rejected without changing state',()=>{
 const e=engine();assert.equal(e.submit({...attack,action:{...attack.action,damage:1000}}).ok,false);
 assert.equal(e.observe().version,0);
 assert.equal(e.submit({...attack,action:{actor:'player',kind:'grant_ability'}}).ok,false);
});
test('duplicate calls and stale revisions cannot repeat rewards or damage',()=>{
 const e=engine();const r=e.submit(attack);assert.deepEqual(e.submit(attack),r);
 assert.equal(e.observe().version,1);assert.equal(e.submit({...attack,id:'b'}).ok,false);
 assert.equal(e.submit({...attack,action:{actor:'enemy',kind:'attack'}}).ok,false);
});
test('private resistance does not alter enemy intention',()=>{
 const a=demoState(), b=demoState();b.player.heatResistance=0;
 const x=new StoryEngine(a,demoRules),y=new StoryEngine(b,demoRules);
 assert.deepEqual(x.cues(),y.cues());
 assert.deepEqual(x.submit({...attack,action:{actor:'enemy',kind:'attack'}}).observations,y.submit({...attack,action:{actor:'enemy',kind:'attack'}}).observations);
});
test('failed event transaction rolls back and does not leak error',()=>{
 const e=new StoryEngine(demoState(),{...demoRules,validate(){throw Error('SECRET');}});
 const r=e.submit(attack);assert.equal(r.ok,false);assert.equal(e.observe().version,0);assert.doesNotMatch(JSON.stringify(r),/SECRET/);
});
