# Security release gates — La Trottola
Status: required before public contributions; not a certification.
## Mandatory controls
- Verify JWT against Supabase Auth on every protected request; derive author from verified identity, never request body. Require verified email; administrator MFA and server-managed role.
- Enforce strict request schema, byte limits, field lengths, maximum 30 days, allowed fields and types; reject unknown keys. Apply per-account and edge/IP quotas, concurrency limits, timeouts and abuse monitoring before paid calls.
- Normalize Unicode; screen multilingual profanity, hate, harassment, sexual content, violence, spam, scams and child safety. Detect contact information, private addresses, child identifiers and sensitive future plans. Human review uncertain cases; never treat regex as comprehensive.
- Accept only HTTPS links; reject credentials, unsafe schemes and suspicious hosts. Never fetch arbitrary URLs server-side without SSRF protections, DNS/IP validation and redirect checks.
- Render user content as text, not HTML. No unrestricted uploads; future uploads require type/size validation, malware screening, metadata stripping and private storage.
- Use RLS and least privilege; anonymous users cannot read submissions, audit logs or drafts. No browser writes to moderation state. Keep service keys in server secrets, never GitHub Pages.
- Require server-side safety, privacy, quality and duplicate checks bound to exact content revision; changes invalidate approval. Compare normalized places, activity order and semantic similarity against published corpus. Human review required for every publication.
- Separate public sanitized projection from private submissions. Never expose author email, private notes, moderation details or account identifiers. Provide reporting, takedown, deletion and retention controls.
- Enforce HTTPS, restrictive CSP, referrer policy, dependency pinning, secret scanning, backups, restore testing, incident response and audit logs. GitHub Pages header limitations must be addressed before production.
## Acceptance tests (must run in staging)
Anonymous access denied; cross-account read denied; authenticated direct insert/update/delete denied; forged admin claims denied; expired/invalid token denied; quota concurrent requests; oversized/malformed JSON; XSS payload rendered inert; unsafe links rejected; multilingual abuse and PII fixtures; moderation timeout fails closed; duplicate and revision checks; unapproved publication denied; deletion and restore; secret scan; mobile accessibility.
## Release decision
Public submission and publishing remain disabled until controls are deployed, independently tested and signed off. No moderation API key or production credentials belong in this repository.
