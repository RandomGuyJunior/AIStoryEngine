// Synthetic test fixture, NOT a canonical progression system.
// The narrator cannot supply damage, ability IDs, or arbitrary state changes.
const exact=(x,keys)=>x && typeof x==='object' && !Array.isArray(x) &&
 Object.keys(x).length===keys.length && keys.every(k=>Object.hasOwn(x,k));
export const demoState=()=>({player:{hp:100,heatResistance:0.85},enemy:{hp:65,awakened:false},distance:3});
export const demoRules={
 observe:s=>({location:'Rocky clearing',characters:[{id:'player',description:s.player.hp>0?'A human stands nearby.':'The human lies motionless.'},{id:'enemy',description:s.enemy.hp>0?'A scaled creature.':'The creature lies motionless.'}]}),
 cues:s=>s.enemy.hp>0?[{actor:'enemy',intention:s.distance>5?'Approach the opponent.':'Attempt to attack the opponent.'}]:[],
 resolve(s,a,emit){
   if(!exact(a,['actor','kind']) || !['player','enemy'].includes(a.actor) || a.kind!=='attack' || s.distance>5 || s[a.actor].hp<=0 || s[a.actor==='player'?'enemy':'player'].hp<=0) throw Error('Invalid action');
   if(a.actor==='player') emit({type:'damage',target:'enemy',amount:23,manifestation:'A blade strikes the creature.'});
   else emit({type:'damage',target:'player',amount:Math.round(40*(1-s.player.heatResistance)*(s.enemy.awakened?1.3:1)),manifestation:'The creature exhales a stream of flames.'});
 },
 apply(s,e){
   if(e.type==='damage') s[e.target].hp=Math.max(0,s[e.target].hp-e.amount);
   else if(e.type==='awaken') s.enemy.awakened=true;
   else throw Error('Unknown event');
 },
 perceive(s,e){
   if(e.type==='awaken') return ['The creature’s veins darken and its muscles tense.'];
   if(e.type==='damage') return [e.manifestation, ...(s[e.target].hp===0?['The target collapses.']:[])];
   return [];
 },
 react(s,e,before,emit){
   if(e.type==='damage' && e.target==='enemy' && before.enemy.hp>50 && s.enemy.hp<=50 && s.enemy.hp>0 && !s.enemy.awakened) emit({type:'awaken'});
 },
 validate(s){
   for(const c of [s.player,s.enemy]) if(!Number.isFinite(c.hp)||c.hp<0||c.hp>100) throw Error('Invalid state');
 }
};
