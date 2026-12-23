# Single active task: Watch Yo Mouf independent voice companion

**Outcome:** Establish and validate an independently hosted voice moderation companion for Dank Shield, preserving its stable core bot.
**Scope:** Initial independent service architecture, private signed control-plane contract, explicit per-member agreement and revocation, DAVE per-speaker receive, bounded AI processing, staff-only incidents, safe migration and capacity validation.
**Status:** PR #1 gateway bootstrap merged; user set Discloud RAM to 768 MB and provided a live Discord `/watchyo` response (gateway online). Voice processing remains disabled. Next isolated slice is a read-only DAVE/Opus dependency preflight on `feat/dave-dependency-preflight-20261012`; live DAVE decode, consented voice admission, cross-bot control, AI triage and capacity remain unvalidated.

## Findings
- Repository `UglyGameFace/Watch-Yo-Mouf` was empty on 2026-10-12, before initialization.
- Source product specification: `UglyGameFace/Dank-Shield#517`. Draft and merged preliminary voice-safety PRs in Dank Shield do **not** establish a production-valid DAVE path.
- Prior Dank Shield UI reported Gemini key configured, but DAVE/voice-safety/paid-project/adult-eligibility host gates unmet and voice safety not running.
- Discord requires DAVE for voice. Python and JavaScript voice-receive libraries have had current DAVE receive regressions. Select a receiver only after verifying end-to-end **decoded** audio using a maintained library and real consented calls.
- The intended control plane is Dank Shield (policy/consent/staff UI). Watch Yo Mouf is the separately invited worker bot with its own token and hosting.

## Existing execution path to trace before code changes
1. In the **actual production branch** of Dank Shield: voice safety settings/verification consent storage → voice-state sessions → single `CommunityVoiceCaptionManager` → DAVE per-speaker reception → Gemini review → staff incident alerts.
2. Validate affected callers, selectors, persistence and opt-out sequence. Do not create duplicate receive paths or two authority sources.
3. Decide specific companion API and shared store based on available Discloud/network/runtime capabilities, protecting per-guild ownership and revocation.
4. Test actual DAVE receiver and documented versions before connecting a voice channel; initial gateway is slash-status only and has no audio path.

## Changes
- `README.md`: product boundaries, privacy gates, setup and acceptance checks.
- `.gitignore`/`.discloudignore`: exclude secrets, recordings and runtime data.
- `main.py`, `watch_yo_mouf/config.py`, `watch_yo_mouf/gateway.py`: isolated environment configuration, automatic/multiworker shard configuration, independent Discord gateway with slash status only.
- `requirements.txt`, `discloud.config` (originally 1024 MB, now owner-adjusted to **768 MB**, Python 3.11), `.env.example`: isolated deployment bootstrap.
- `tests/test_config.py`, `tests/test_gateway.py`, `.github/workflows/test.yml`: offline regression tests and Python 3.11/3.13 CI.

## Validation
- Repository existence and emptiness verified using connected GitHub read actions.
- Six configuration tests passed locally; `compileall` passed locally. Local package install was blocked by network restrictions. GitHub Actions installed pinned `discord.py==2.7.1`, compiled the project and passed all **9 unit tests** for Python 3.11 and Python 3.13 on implementation SHA `0adbe820af42f244d58aed8cf1dfcdb282ec5207`. Original CI failure was test cleanup calling `AutoShardedClient.close()` before login initialized its internal shard queue; corrected the test to not close a never-connected client and added direct admin authorization checks. Real Discord login, DAVE/multi-speaker tests, Android or Discloud acceptance and 10k-usage load remain unverified.
- No access to Discord Developer Portal credentials via GitHub. Do not request posting secrets into chat.

## Cleanup and conflicts
- No pre-existing Watch Yo Mouf files to conflict with. The gateway uses `discord.AutoShardedClient` rather than a second bot command/message handler; no audio listeners or alternative consent implementations have been introduced.
- Do not delete or change the current Dank Shield receiver until a verified migration canary and rollback path exist.

## Blockers and risks
- Need actual tested DAVE receive stack before asserting viability.
- Need explicit consent sync and privacy/legal/provider eligibility gates.
- Need isolated hosting, secrets, traffic quotas and measured worker capacity.
- The bot is **not deployed and not monitoring**.

## Backlog
- Rich multi-VC policy, additional model vendors, optional auto-enforcement and claimed competitor superiority only after the initial live receive/advisory flow and validation meet DoD.

## Pull request checkpoint
- Historical PR #1 **merged**: https://github.com/UglyGameFace/Watch-Yo-Mouf/pull/1; initial base `main` was `0b61a56b5511c87c8ee1f3975892861076ce8eb7`.
- Focused GitHub Actions run #38316601314: Python 3.11 and 3.13 jobs passed after fixing unconnected-client cleanup. Do not merge based solely on unit checks. Source remains gateway-only, audio entirely inactive.
- Discloud RAM allocation is now **768 MB**, as the owner confirmed and `discloud.config` records. This is not a tested figure for concurrent voice rooms or 10,000 installed guilds. Measure memory and CPU with real load.

## Next step
Validate this draft gateway bootstrap CI and real Discord login on a consenting test guild; then trace the current Dank Shield voice consent/store and pinned `community_voice_receive.py` DAVE receive implementation before writing any Watch Yo Mouf audio canary. Keep receiver/consent/policy migration as the **same active task** and leave listening disabled until the privacy and DAVE gates pass.

## 2026-10-12 continuation: DAVE dependency prerequisite slice

- **Scope:** Continue active Watch Yo Mouf / Dank Shield Voice Safety #517, no unrelated bot changes.
- **Current branch:** `feat/dave-dependency-preflight-20261012`, from merged Watch Yo Mouf `main` SHA `3c0957b244094b8c853a21bf682ce6248559cafe`. PR #1 merged and `discloud.config` is already `RAM=768` per owner.
- **Live checkpoint:** User-provided Discord screenshot of `/watchyo` confirms application installation, command registration, a responding bot gateway, and voice safety disabled. This is **not** proof of audio receive or STT.
- **Source trace:** Dank Shield's voice-safety integration branch `aaa-cinema-pre-pregateway-bind` at SHA `81b85ce16a3c84209e7cb7b3853d334604bafae6`: `voice_safety_consent.py` owns versioned member acceptance in existing member settings, `public_voice_safety.py` owns staff configuration/notice, `community_voice_caption_runtime.py` and `community_voice_receive.py` own the in-process DAVE receive lifecycle, `voice_safety_policy.py` owns advisory classification. Current standalone Watch Yo Mouf must **not** duplicate those authorities or start a competing capture listener.
- **Dependency finding:** Current Dank Shield receive pins discord.py[voice] 2.7.1, voice_recv commit `03dd1e2dafe85522cc458441cd5b143b136ac836` (inbound `_dave_decrypt`), and bundled libopus 0.1.1. The pinned upstream commit was inspected; static DAVE hook presence is not proof of real decoded traffic.
- **Changes:** Watch Yo Mouf requirements now pin the identical receive/Opus stack; `voice_readiness.py` performs import/hook/native decoder readiness only, with explicit failure reasons and no microphone connection. Staff-only `/watchyo` reports prerequisite status while continuing to say voice moderation is disabled. CI adds real import/native ABI and negative tests. README refreshed with deployment state and limits.
- **Validation:** PR #2 exact-head `e0624aa874acb14d96b76a39e29d2545d2f24c0d`, GitHub Actions run `38320148610` **passed** dependency installation, compilation, full unittest discovery, and secret-file checks on Python 3.11 and 3.13. Real dependency imports and bundled Opus decoder ABI were checked. No Discord DAVE call was performed in this change; updated Discloud 768 MB install/load and speaker tests require later canaries.
- **Cleanup/conflicts:** No existing companion receive implementation was replaced; current Dank Shield capture code remains untouched. No raw audio/transcripts introduced or persisted.
- **Blockers/risks:** Need exact-head CI and live dependency canary; then authenticated, versioned Dank Shield policy/consent transport, one-per-guild receiver lease/fencing, fail-closed withdrawal, and consented DAVE receive validation before enabling any audio.
- **Backlog:** Existing multi-VC policy, VoicePatrol performance benchmarking, automated sanctions, AntiNuke owner UX and branding requests remain outside this narrow slice.
- **Next step:** Finish PR #2 diff review and final exact-head CI on any checkpoint edits. After merging the narrow prerequisite, perform a 768 MB Discloud canary of updated `/watchyo`. Then implement and validate a single explicit-consent, isolated DAVE decode canary without switching task.


## 2026-10-12 post-PR #2 active handoff contract

- **Active task:** Watch Yo Mouf #517 independent voice moderation integration; no task switch.
- **Current branch:** `feat/signed-voice-control-contract-20261012`, based on Watch Yo Mouf `main` `6292b3e1634951c4303a4abbc003ee6b4abfcc70`. PR #2 merged. User's existing Discloud allocation is 768 MB. Initial gateway/live `/watchyo` verified previously; the **PR #2 decoder-ready message has not been reverified on the new deployment**.
- **Source-of-truth:** Dank Shield Discloud integration branch `aaa-cinema-pre-pregateway-bind` @ `81b85ce16a3c84209e7cb7b3853d334604bafae6` owns `public_voice_safety.py`, `voice_safety_consent.py`, `community_voice_caption_runtime.py` and `voice_safety_policy.py`. Separate public `main` may not reflect currently deployed Voice Safety. Voice Safety agreement `voice_safety_agreement_v1` is stored per guild/member and only affirmative disclosed records qualify. Cross-host structured Bot API is bound to `127.0.0.1` by default, so no accessible shared transport or distributed lease can be assumed.
- **Requirement/root issue:** The independent gateway lacks authoritative, authenticated cross-host voice policy and real-time opt-out/ownership updates; importing voice dependencies alone does not establish microphone admission or safe cutover.
- **Scope:** Versioned HMAC control-envelope contract with short expiry, per-guild monotonic sequences, nonce, exact schema, tamper/replay rejection, and conservative stop/revocation precedence. No HTTP/Discord transport, recording, AI keys, or competing voice receiver. `ControlGate.admits_audio` returns false unconditionally.
- **Changes:** `watch_yo_mouf/voice_control.py`, `tests/test_voice_control.py`, README and this task record only. No changes to Dank Shield production or its existing receiver.
- **Validation:** Check exact-head Python 3.11/3.13 CI, secrets scan, compilation, final diff. All live network, consent sync, DAVE decryption, joint-guild ownership lease, forced stop on lost service, revocation after restart, and 768 MB soak remain untested.
- **Cleanup/conflicts:** No extra API, persistent store or audio listener introduced. Existing shared API is localhost-only; never open publicly merely to connect the two bots.
- **Blockers/risks:** Need authenticated reachability between Discloud apps, correctly scoped shared secret, centrally enforced fencing/lease in an available durable store, authoritative revocation events and readbacks, and real shared-machine/multiworker failure tests before connecting voice. Signed messages **are not** a distributed lease or proof of consent.
- **Backlog:** Automatic punitive actions, 10k concurrent rooms, unrelated AntiNuke changes, other user-requested redesigns.
- **Next:** Validate this PR. Select a real transport and store after checking Discloud reachability and available quotas, then implement sender/receiver with authoritative consent/lease checks and controlled DAVE canary under the same #517 task.


## 2026-10-12 active continuation: private cross-Discloud bridge

- **Active/outcome:** Continue #517 Watch Yo Mouf voice moderation integration, without opening audio, altering existing Dank Shield receiver ownership, or switching tasks.
- **Source state:** Watch Yo Mouf PR #3 merged to main `ccc981189e73486fdd5eb7837316c0661b50ddec`; initial live `/watchyo` response verified by user, but updated PR #2/3 builds not rechecked on Discloud. Dank Shield target branch `aaa-cinema-pre-pregateway-bind` at `81b85ce16a3c84209e7cb7b3853d334604bafae6`. Separate public Dank Shield `main` differs, so PR must be based on the actual Discloud integration branch.
- **Root requirement:** Need authenticated host-to-host link before safe lease and per-member consent transport. Existing general Bot API binds `127.0.0.1:8081` and cannot be reached by Watch Yo Mouf without unsafe exposure. Discloud docs identify a private VLAN route; Dank Shield already has `VLAN=true, HOSTNAME=dankbot`.
- **Scope/changes:** Paired branches `Watch-Yo-Mouf:feat/voice-vlan-bridge-preflight-20261012` and `Dank-Shield:feat/517-private-companion-bridge-20261012`. Watch joins VLAN as `watchyomouf` while remaining `RAM=768`. Dedicated Dank Shield private `GET /v1/status` on port 8097, explicitly opt-in by env; one-time 30-second nonce and HMAC request/response, no public API or consent data. Watch's staff-only `/watchyo` checks this on demand with 1.5-second budget. Same source/interop fixture is vendored into both independent apps. Existing signed control contract is untouched.
- **Validation:** Pending exact-head GitHub Actions for both PRs. Cross-repo golden HMAC test; forged/tampered/stale request, response signature and non-recording assertions. Neither repo's deployment nor real VLAN connectivity has been verified. GitHub compilation/tests cannot establish reachability, no externally exposed port, or listener CPU overhead under Discloud.
- **Cleanup/conflicts:** No existing Discord voice receiver, guild config store, consent handler, general API authentication, Supabase, or website 8080 route altered. Narrow new opt-in listener bound to 8097 only. All enabling variables default to false.
- **Blockers/risks:** Need both PRs CI green, Discloud configuration of one new random shared key on both apps, VLAN routing, real Android /watchyo status, 768 MB memory checks. Cross-host consent propagation and centrally fenced receiver lease are **still absent**; audio remains off until proven.
- **Backlog:** Separate unrelated AntiNuke/branding feature requests not included. No punishment automation, 10k simultaneous VC claims, or broad redesign.
- **Next:** Validate both PR heads, review diffs, then staged merge (Dank Shield deployment branch first, Watch second), set matching private credentials and enable diagnostic only. Following live network acceptance, implement lease+consent transport within same active #517 task and run real opt-in DAVE decode.


## 2026-10-12 private bridge "unavailable" live diagnostic follow-up
- **Active task:** Watch Yo Mouf Voice Safety #517 only.
- **Evidence:** User Discord `/watchyo` screenshot at 8:53 PM shows gateway online, DAVE PCM dependency preflight passed but live DAVE unverified, and `Private Dank Shield bridge: unavailable`. The old `private_bridge_status()` returned exactly `unavailable` for any of missing/weak Watch secret, DNS, private port refusal, timeout, HTTP non-200, and signed-response rejection. This does **not** prove which condition caused the error or that Dank Shield has the right secret.
- **Merged bases:** Watch Yo Mouf PR #4 merged to `main` SHA `77c892c68bdd52bfeeab42db20932620f27c97f5`. Dank Shield PR #526 merged on `aaa-cinema-pre-pregateway-bind` SHA `6dba15a1ea705459db1e17bd312123a53c43dad1`. No evidence from GitHub confirms that both were deployed to their Discloud running containers.
- **Current branch:** `fix/voice-bridge-actionable-diagnostics-20261012` on Watch Yo Mouf main. No other repo changes.
- **Change:** Replace ambiguous private-bridge catch-all result with safe, non-secret stage identifiers for missing configuration, DNS lookup, connection refused, timeout, HTTP auth/disabled/404, and invalid HMAC response; prevent environment HTTP proxy usage. Add mocked network/security cases and run exact-head CI. No consumer-selected URL or new privileges.
- **Acceptance:** User redeploys Watch Yo Mouf 768 MB and runs staff-only `/watchyo`; collect the specific status label and corresponding Dank Shield private bridge listener startup line. Never ask for or post real secrets. Only positive authenticated private link allows continuing to lease/consent; **not** live audio permission.
- **Next:** Resolve the identified VLAN/credential failure based on the specific new status. Preserve hard-off audio, Dank Shield's current sole receiver authority, and same active #517 task.


## 2026-10-12: signed VLAN authenticated, member eligibility prerequisite draft
- **Active task:** Voice Safety #517; no other implementation active.
- **Live evidence:** Discord /watchyo showed gateway online and signed Dank Shield bridge `authenticated (diagnostics only)`. DAVE/Opus preflight passed, live receive not tested.
- **Branches:** Watch Yo Mouf `feat/517-voice-member-readonly-v1-20261012` based on main `a8ba588f68ac630449ce958fb63e9fc67d95689e`; paired Dank Shield same branch name based on Discloud integration `5ff59ee1ff995a1420fc7a540b5bef35e97be149`.
- **Source of truth:** Dank Shield voice_safety_consent and guild_config; existing CommunityVoiceCaptionManager still owns receiver. Watch control gate admits zero audio.
- **Change:** New private 8097 signed POST eligibility read using existing shared bridge secret and replay cache. Binds exact guild/member/channel IDs to a short-lived HMAC request, signs response to same nonce/request. Fresh consent and configured room flags only; never returns IDs or audio and explicitly denies voice capture. Watch client is on-demand, no persistent cache or automatic use.
- **Validation:** Paired exact-head CI and tests required; live private eligibility call not yet verified. Old status endpoint and public Bot API untouched.
- **Risk:** Snapshot can become stale after opt-out; no durable fenced lease, revocation stream, cross-process cutover, DAVE live receive, or measured scale. Audio stays off.
- **Next:** Check CI and diffs on both draft PRs, deploy Dank Shield first for a private read-only canary, then design/test durable lease and revocation before voice capture.


## 2026-10-12 next #517 slice: Discord self-only eligibility canary
- **Active task/outcome:** #517 standalone voice safety integration; validate signed member eligibility live without monitoring. Single active task lock preserved.
- **Verified checkpoint:** Watch Yo Mouf `main` merge `0d1c951aed3e10aa259aac694b9eaee34099ef65` (PR #6); Dank Shield Discloud integration PR #531 merge `c93098ce71cf3ae48422586bcba8957a9e3786a8`. CI green on both PRs; owner Discloud confirms Dank Shield last commit, startup logs show VLAN port 8097 listening and healthy process; earlier `/watchyo` showed authenticated read-only status handshake. No live member eligibility call has been demonstrated.
- **Current branch/scope:** `feat/517-discord-consent-canary-20261012` from Watch Yo Mouf main. No Dank Shield branch/code change or new environment variables. Keep only `/watchyo` status command.
- **Root cause / existing path:** The signed member client was merged in Watch Yo Mouf but had no authenticated, staff-initiated Discord UI caller; therefore the original `/watchyo` message did not validate POST `/v1/member-eligibility`. Current status checks only GET `/v1/status`; no audio receiver is instantiated.
- **Changes:** Existing staff-only ephemeral status includes a short-lived author-restricted `Test My Consent` button. Check requires staff currently in a VC, sends guild ID + caller's own ID + selected active VC ID over fixed private VLAN to the existing authoritative Dank Shield service. Renders only consent and policy-match booleans or a generic fail-closed outcome, explicitly states capture off. No passive polling, new commands, other-user queries or recording.
- **Validation:** Exact-head Python 3.11/3.13 tests and compile in CI required; tests cover existing /watchyo admin gate, author-only button, no voice state/no network, consent positive/negative, signed-endpoint failure, no public messages. Real Discloud canary remains for owner after merge/redeploy.
- **Cleanup/conflicts:** Reuse `read_member_eligibility`, existing gateway and no new receive path. Preserve historic status and settings. No direct changes to Dank Shield consent/lease or Supabase schema.
- **Blockers/risks:** Staff user's Discord voice state must be observable by the companion gateway; the monitored VC must be configured and available. Live endpoint remains untested until owner clicks. Consent snapshot cannot authorize audio. Durable lease/fencing, immediate opt-out enforcement across hosts, DAVE live decode and scale proof not implemented.
- **Next:** Check CI and diff, merge/deploy Watch Yo Mouf if green, owner performs self-check from Android while in test VC, and validates withdrawn agreement. Then implement actual lease/revocation gates before any audio capture.


## Voice #517: user repro of failed read-only consent POST; diagnostic branch
- **Repro:** User Android screenshot at 11:52 PM shows /watchyo GET status authenticated, but author-restricted self-consent POST returns generic failure. Watch PR #7 merged to main `006f479460771cbb8897a74de5497be3064043ab`. Dank Shield PR #531 merged to integration at `c93098ce71cf3ae48422586bcba8957a9e3786a8`; user logs confirm port 8097 listening after restart. User reported correct Discloud commit. POST's actual HTTP/transport stage is still unverified.
- **Source trace:** `watch_yo_mouf.voice_member_client` uses `http://dankbot:8097/v1/member-eligibility`, 1.5s total; `stoney_verify.voice_companion_bridge` registers POST, performs HMAC/replay checks and reads fresh guild config + voice consent. Both repos' wire implementations are identical. Unknown failure currently collapsed to `None` by Watch. Do not guess at keys, request format, or config from this screenshot.
- **Active task and branch:** Voice #517 only, Watch branch `fix/517-member-eligibility-stage-diagnostics-20261012` from Watch main `006f4794`. No Dank Shield changes or env changes.
- **Change:** Read-only POST diagnostic returns stage without raw errors/body/IDs or secrets. HTTP status, timeout, network/refusal, invalid signed reply all distinguished. POST total timeout adjusted 1.5s→6.0s for fresh Supabase reads after deferring Discord interaction. Original read_member_eligibility API remains fail-closed wrapper; GET unchanged; capture always off. Updated Discord self-check displays stage only when POST fails.
- **Validation:** Exact-head Python 3.11/3.13 CI pending plus tests HTTP codes, timeout, invalid request, privacy and compatibility. No live POST evidence yet.
- **Next:** Merge if all tests pass and deploy Watch main; user repeats self-only /watchyo button while in configured VC and sends stage. Then correct proven runtime cause only. Later work within #517: durable cross-process receiver fencing, immediate opt-out, live DAVE and load proof. No microphone activation by this patch.

## 2026-11-08: Local Vosk + RivaL implementation checkpoint

- **Same active issue:** Dank Shield Voice Safety #517, paired with Dank Shield PR #835 and Watch PR #10. Existing Dank Shield `CommunityVoiceCaptionManager` retains **sole DAVE receive ownership**; Watch does not create a second Discord voice connection.
- **Watch implementation:** signed/nonce-replay-protected, bounded 16 kHz mono PCM processing on private VLAN port 8098; a single optional CPU Vosk recognizer and HMAC-authenticated text replies. `/watchyo` shows STT model state. No transcript/audio storage, automated bans, additional Discord receive identity, or member enumeration.
- **Model:** optional `vosk==0.3.45`, English small model, first initialization via Vosk's official model cache or private model directory. The host allocation stays 768 MB. Memory and latency on actual Discloud are NOT yet proven.
- **Activation defaults:** `WATCH_YO_MOUF_STT_ENABLED=false`, independent `WATCH_YO_MOUF_AUDIO_SECRET` required. RivaL's existing `/v1/moderate` voice endpoint remains independently token-gated and also default OFF. No credentials committed.
- **Dank paired implementation:** existing per-speaker consent admission, segmenter and PCM resampler feed Watch over HMAC, then local RivaL LFM3 classified advisories go only to the selected private staff channel. Membership-only agreement and auto-backfill no longer authorize voice processing. No punitive actions.
- **Validation:** Review paired exact-head Python CI, HMAC/replay/429/503/overload, user revocation and integration tests. A successful off-host test is NOT a live Discord DAVE/key-rekey, Vosk memory or real staff-delivery acceptance. Keep remote/STT enable flags off until one consented guild canary proves the actual stack.
- **Next:** Resolve current PR CI, merge in order (Watch first, Dank next), validate deployments and privately scoped tokens, then conduct a monitored single-room live DAVE+Vosk+RivaL trial and measure latency/false positives/CPU/RAM. No hidden audio and no automatic severe moderation.

## 2026-12-22 · Mobile staff diagnostics

Branch `feat/discord-december-2026`. The status command waited on a network check before responding and presented every diagnostic in one paragraph. It now acknowledges privately first, presents collapsible readiness and test explanations and retains both staff controls. An explicit unsupported form response gets a classic display. Voice ownership, consent and recording behavior are unchanged. All 63 offline tests and compile checks passed. Verify a staff and non-staff tap on Discord after deployment. No new intents or migrations.
