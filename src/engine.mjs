import { randomUUID } from 'node:crypto';

// Trusted system definitions and private state must never be exposed as model tools.
export class StoryEngine {
  #state; #rules; #receipts = new Map(); #events = [];
  constructor(state, rules) {
    this.#state = structuredClone(state);
    this.#rules = rules;
    this.#state.version = 0;
  }
  observe() {
    return structuredClone({version:this.#state.version, scene:this.#rules.observe(this.#state)});
  }
  cues() {
    return structuredClone({version:this.#state.version, cues:this.#rules.cues(this.#state)});
  }
  submit(request) {
    // All outcomes originate in trusted system code. No generic state mutation.
    if (!request || typeof request !== 'object' ||
        Object.keys(request).some(k=>!['id','version','action'].includes(k)) ||
        typeof request.id !== 'string' || !request.id || request.id.length>128 ||
        !Number.isSafeInteger(request.version)) return {ok:false, reason:'Invalid request'};
    const fingerprint=JSON.stringify(request);
    const previous=this.#receipts.get(request.id);
    if(previous) return previous.fingerprint===fingerprint ? structuredClone(previous.result) : {ok:false,reason:'Request ID already used'};
    if(request.version!==this.#state.version) return {ok:false,reason:'Scene changed; observe again'};
    const draft=structuredClone(this.#state);
    const queue=[], observations=[], audit=[];
    const emit=event=>queue.push(event);
    try {
      this.#rules.resolve(draft,structuredClone(request.action),emit);
      for(let i=0;i<queue.length;i++) {
        if(i>=256) throw Error('Event limit');
        const event=queue[i];
        const before=structuredClone(draft);
        this.#rules.apply(draft,event,emit);
        audit.push(structuredClone(event));
        const visible=this.#rules.perceive(draft,event,before);
        if(visible) observations.push(...visible);
        this.#rules.react(draft,event,before,emit);
      }
      this.#rules.validate(draft);
      draft.version++;
      const result={ok:true,version:draft.version,observations};
      this.#state=draft;
      this.#events.push({id:randomUUID(),request:request.id,events:audit,version:draft.version});
      this.#receipts.set(request.id,{fingerprint,result:structuredClone(result)});
      return structuredClone(result);
    } catch {
      // Internal exceptions may contain secret mechanical details; never forward them.
      return {ok:false,reason:'Action could not be resolved'};
    }
  }
}
