# Architecture contract

The AI is a narrator/observer. Private mechanical state is authoritative. Model-facing functions must return explicit allowlisted perception DTOs, not redacted copies of the world. The player panel is a separate projection, not a model tool. No inference API is required by the engine.

- Trusted system modules determine action eligibility, costs, outcomes, progression, automatic triggers and event chains. No model-facing set-stat, award-XP or grant-ability operations.
- Ability and effect definitions must include a concise sensory manifestation (or explicitly none). Descriptions must be filtered by scene perspective and senses.
- NPC intentions originate in private mechanics and individual knowledge, never hidden player statistics. The narrator receives behavior cues rather than hidden ability names, thresholds or tactical reasons. The narrator submits attempts, not success.
- Knowledge must track acquisition and provenance per character. Objective truth, belief and observation are separate. Encounter generation must not read hidden player statistics.
- Transactions, version checks, idempotency, and private audit events protect state. Persist these together when adding database storage.
- The prototype has in-memory state and a synthetic fixture only. It is not a production security boundary: authenticated campaign ownership, actor authorization, opaque intent tokens, spatial/perception and knowledge ledgers, persistent transactions, and separately scoped UI/model access are required before exposure.
- Shared ChatGPT context cannot be made to forget information already supplied. No claim that a plugin can block all inaccurate prose.

## Source integration plan

Torben v10 and Mad Science v5.6 contain Python implementations and JSON data. Preserve their behavior through adapters and run upstream tests before porting or modifying. Ninefold Heavens v2.5 is a mechanics reference; keep OPEN items unresolved. Character knowledge, worldbuilding and narrative writing references inform later modules. Original files are intentionally not committed to this public repository.
