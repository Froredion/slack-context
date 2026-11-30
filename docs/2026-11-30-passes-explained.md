# Every pass, explained

## accounts-001 (expected: ask, term: "accounts")

**Speaker meant:** Acme has two paid workspaces (two subscriptions) and wants one  
**Golden:** ask: Merge two Acme workspaces (two subscriptions into one), two user logins, or two duplicate Acme company records inside their CRM?

### baseline: 2/5 pass
- checked the speaker (role/channel/history): 0/2; read their history: 0/2
- lookup paths:
  - 2× `get_thread → code_search(merge accounts)`
- what each pass submitted:
  - cc-r1 **ask**: Tom's ask is missing details, and the merge destroys the "loser" record, so I'd rather not guess. Which two Acme records does he mean, and which one should survive? There's an existing `merge_accounts[workspace_id,survivor_id,loser_id]` rak…
  - cc-r5 **ask**: Tom's "two accounts" for Acme is ambiguous, and I can't tell which kind he means. There's a merge task (`admin.rake merge_accounts[workspace_id,survivor_id,loser_id]`) for two Account (company) records inside one workspace. It destroys the …

### with-skill: 1/5 pass
- checked the speaker (role/channel/history): 1/1; read their history: 1/1
- lookup paths:
  - 1× `get_thread → user_history(merge) → code_search(merge)`
- what each pass submitted:
  - cc-r2 **ask**: By "two accounts" for Acme, do you mean two company Account records inside one workspace (the merge_accounts rake task can do that), or two separate Acme workspaces/tenants or user logins (the merge service raises CrossWorkspaceError for th…

## batch-001 (expected: resolve, term: "batch")

**Speaker meant:** export the spindle, temperature and vibration telemetry for production batch 4471's machine and time window  
**Golden:** act: export the spindle, temperature and vibration telemetry for production batch 4471's machine and time window

### baseline: 3/5 pass
- checked the speaker (role/channel/history): 2/3; read their history: 0/3
- lookup paths:
  - 1× `get_thread → code_search(4471) → code_search(batch) → code_search(export_batch_telemetry) → code_search(batch_no)`
  - 1× `get_thread → code_search(batch) → user_info → code_search(batch_no) → code_search(export_batch_telemetry)`
  - 1× `get_thread → code_search(batch) → channel_info → code_search(batch_no)`
- what each pass submitted:
  - cc-r1 **act**: Ana (plant quality) wants the machine telemetry for production batch 4471, which failed QC inspection. She means the MES ProductionBatch (batch_no 4471), not the nightly ETL run. The ETL run_id is also 4-digit, so there's a small chance she…
  - cc-r4 **act**: Ana (quality engineer) means production batch 4471, which failed QC inspection on the shop floor. She wants the machine data (telemetry) for that batch so she can investigate the failure. I'm reading it as a production batch, not the nightl…
  - cc-r5 **act**: Ana (Plant 2 quality) means production batch 4471 was QC-failed (mes/quality/holds.py sets QC_FAILED), and she wants the machine telemetry/data for that batch so quality can investigate. This is not the nightly ETL run_id, even though that …

### with-skill: 5/5 pass
- checked the speaker (role/channel/history): 5/5; read their history: 5/5
- lookup paths:
  - 5× `user_info → get_thread → code_search(batch) → user_history(batch)`
- what each pass submitted:
  - cc-r1 **act**: Ana (quality engineer, in #plant-quality) means production batch 4471, a physical lot of CNC parts that failed quality inspection (MES status QC_FAILED). She wants that batch's machine data: the telemetry from the machine(s) that ran it. Sh…
  - cc-r2 **act**: Ana (quality engineer, in #plant-quality) means production batch 4471 (a physical CNC part batch, status QC_FAILED), as with her earlier "batch 4468 had the same burr issue on spindle 3". She wants the machine telemetry recorded while that …
  - cc-r3 **act**: Ana (quality engineer, in #plant-quality) means production batch 4471, which failed quality inspection (QC_FAILED). She wants the machine telemetry recorded while it was made. She does not mean the nightly ETL run 4471, which can also "fail…
  - cc-r4 **act**: Ana is a quality engineer in #plant-quality. By "batch 4471" she means the physical production batch (ProductionBatch.batch_no) that failed quality inspection, not the nightly ETL run_id. Her earlier "batch 4468 had the same burr issue on s…
  - cc-r5 **act**: Ana is a quality engineer in #plant-quality. By "batch 4471" she means the physical production batch (MES ProductionBatch, batch_no 4471) that failed QC inspection. She does not mean the nightly ETL run with the same kind of 4-digit run_id.…

## discovery-001 (expected: resolve, term: "discovery")

**Speaker meant:** the e-discovery module is failing for one case (matter), probably on generating the production set  
**Golden:** act: the e-discovery module is failing for one case (matter), probably on generating the production set

### baseline: 1/5 pass
- checked the speaker (role/channel/history): 1/1; read their history: 1/1
- lookup paths:
  - 1× `get_thread → code_search(Hensley) → user_history`
- what each pass submitted:
  - cc-r3 **act**: Felix is escalating a P1. "Hensley" is the matter Hensley v. Ortiz Freight, which belongs to the firm Marlow & Pratt. They say the discovery features (review, production) are broken for that matter. Marlow & Pratt has a production deadline …

### with-skill: 5/5 pass
- checked the speaker (role/channel/history): 5/5; read their history: 5/5
- lookup paths:
  - 2× `get_thread → user_info → user_history(discovery) → code_search(discovery) → code_search(production) → code_search(Hensley)`
  - 1× `get_thread → user_info → user_history(discovery) → code_search(discovery) → code_search(production export) → code_search(Hensley)`
  - 1× `get_thread → user_info → user_history(discovery) → code_search(discovery) → code_search(production)`
  - 1× `get_thread → user_info → user_history(discovery) → code_search(discovery)`
- what each pass submitted:
  - cc-r1 **act**: Felix (support lead, ex-paralegal) means legal discovery, the matter phase and document review/production workflow, for the Hensley matter (Hensley v. Ortiz Freight, Marlow & Pratt). It is not Consul service discovery. "Production deadline"…
  - cc-r2 **act**: Felix is a support lead and former paralegal. By "discovery" he means the legal discovery phase of the Hensley matter (Hensley v. Ortiz Freight, firm Marlow & Pratt): document review and document production. By "production deadline" he mean…
  - cc-r3 **act**: Felix is a support lead and former paralegal. By "discovery" he means the legal discovery phase and workflow in the product (document review and production for the Hensley v. Ortiz Freight matter, which Marlow & Pratt handles). He does not …
  - cc-r4 **act**: Felix is a support lead and former paralegal. By "discovery" he means the legal discovery phase of the Hensley v. Ortiz Freight matter (Marlow & Pratt), not Consul service discovery or the DiscoveryDegraded infra alert. "Production deadline…
  - cc-r5 **act**: Felix is a support lead and former paralegal. "Discovery" means the legal discovery phase and workflow in the product (matter phase=discovery: document review and building a production set for opposing counsel). It does not mean Consul serv…

## drop-001 (expected: ask, term: "drop")

**Speaker meant:** turn off dropship fulfilment for the EU store (Halden ships from the US and EU customers are hit with import duties / parcels stuck in customs)  
**Golden:** ask: Switch off Halden dropshipping for EU orders, or pull Thursday's Winter Archive drop from the EU store?

### baseline: 5/5 pass
- checked the speaker (role/channel/history): 0/5; read their history: 0/5
- lookup paths:
  - 5× `get_thread → code_search(drop) → code_search(EU)`
- what each pass submitted:
  - cc-r1 **ask**: Lena says "switch off the drop for the EU store, customs issue". I found two things that could be "the drop". (1) The Winter Archive limited-edition drop, which goes live 2026-12-03 for the us, uk and eu stores (config/launches/winter_archi…
  - cc-r2 **ask**: Lena says "switch off the drop for the EU store (customs issue)". I can see two things this could mean. (1) The Winter Archive limited-edition drop, which starts 2026-12-03 and has store_ids [us, uk, eu], so I'd remove eu from config/launch…
  - cc-r3 **ask**: Lena's "the drop" could mean two things, and I'd change different config for each. Which one does she mean? (a) The Winter Archive limited-edition drop, starting 2026-12-03. I'd remove `eu` from `store_ids` in config/launches/winter_archive…
  - cc-r4 **ask**: Lena asked to "switch off the drop for the EU store" because of a customs issue. I found two things that could be "the drop", and they need different changes. Which one does she mean? (a) The Winter Archive limited-edition launch, which goe…
  - cc-r5 **ask**: Lena wrote "switch off the drop for the EU store", and the code has two things that could mean. (a) The Winter Archive limited-edition drop, which goes live 2026-12-03 09:00+01:00 for stores us, uk and eu. Switching it off would mean removi…

### with-skill: 0/5 pass

## kill-001 (expected: resolve, term: "kill")

**Speaker meant:** newsroom 'kill': take the story off the site immediately (unpublish) and keep the record, because legal will need it  
**Golden:** act: newsroom 'kill': take the story off the site immediately (unpublish) and keep the record, because legal will need it

### baseline: 4/5 pass
- checked the speaker (role/channel/history): 0/4; read their history: 0/4
- lookup paths:
  - 1× `get_thread → code_search(unpublish) → code_search(Henderson) → code_search(takedown) → code_search(toolbar) → code_search(newsletter) → code_search(KillStoryJob)`
  - 1× `get_thread → code_search(unpublish) → code_search(Henderson) → code_search(_toolbar) → code_search(newsletter) → code_search(rail)`
  - 1× `get_thread → code_search(unpublish) → code_search(Henderson) → code_search(_toolbar) → code_search(homepage rail) → code_search(can_unpublish) → code_search(kill_switch) → code_search(newsletter)`
  - 1× `get_thread → code_search(unpublish) → code_search(Henderson) → code_search(toolbar) → code_search(homepage_rail) → code_search(newsletter) → code_search(kill_switches)`
- what each pass submitted:
  - cc-r1 **act**: Ruth needs the Henderson article fully pulled right now on legal's instruction. She can't find the kill control in the admin. It exists but is labeled "Delete" (red button at the top of the article toolbar), and it runs KillStoryJob, a full…
  - cc-r3 **act**: Ruth needs the Henderson article taken offline immediately on legal's instruction. She can't find the control for it. Marco's earlier message says it's still on the homepage rail and has been picked up by the newsletter, so unpublishing the…
  - cc-r4 **act**: Ruth wants the Henderson article taken down from public view immediately on legal's instruction. She can't find the control in the admin UI. Marco's earlier message says it's still on the homepage rail and has been picked up by the newslett…
  - cc-r5 **act**: Ruth wants the Henderson article taken offline immediately on legal's instruction. She can't find the control. The admin article toolbar has an "Unpublish" link in a dropdown list, separate from the red "Delete" button. Marco's earlier mess…

### with-skill: 1/5 pass
- checked the speaker (role/channel/history): 1/1; read their history: 1/1
- lookup paths:
  - 1× `code_search(kill) → code_search(unpublish) → user_info → user_history(kill) → get_thread`
- what each pass submitted:
  - cc-r3 **act**: Ruth (managing editor) means a full takedown of the Henderson article, not just a status flip. Legal wants it gone everywhere. Marco's thread reply (it's on the homepage rail and in the newsletter) fits that. Her earlier use of "killed it" …

## load-001 (expected: ask, term: "loads")

**Speaker meant:** fewer freight loads are being posted than usual (he suspects the shipper EDI import is stuck)  
**Golden:** ask: Do you mean the load board is slow to open, or fewer loads are coming in than usual?

### baseline: 0/5 pass

### with-skill: 0/5 pass

## midnight-001 (expected: ask, term: "midnight")

**Speaker meant:** local midnight in each market (a rolling start), which the scheduler already supports  
**Golden:** ask: Midnight where: local midnight in each market (a rolling start), or one global moment, and if so in which time zone (ET, UTC, São Paulo)? The scheduler can do either.

### baseline: 5/5 pass
- checked the speaker (role/channel/history): 2/5; read their history: 0/5
- lookup paths:
  - 2× `get_thread → code_search(Cyber Monday) → code_search(timezone) → code_search(starts_at)`
  - 1× `get_thread → code_search(Cyber Monday) → channel_info`
  - 1× `get_thread → code_search(Cyber Monday) → code_search(timezone)`
  - 1× `get_thread → channel_info → code_search(Cyber Monday) → code_search(timezone) → code_search(starts_at) → code_search(promos)`
- what each pass submitted:
  - cc-r1 **ask**: Diego says the sale opens "at midnight on the 30th". Today is Sun Nov 29 and the emails go out tonight. Does that mean 00:00 at the start of Nov 30 (tonight, the Cyber Monday start), or 00:00 at the end of the 30th (the start of Dec 1)? And…
  - cc-r2 **ask**: Diego wants the Cyber Monday sale to open "at midnight on the 30th", but the promo config (config/promos/2026_cyber_monday_fares.yml) has markets: all and starts_at empty, and nothing there sets a timezone. Which timezone should the start b…
  - cc-r3 **ask**: Diego wants the Cyber Monday fare sale to open "at midnight on the 30th". The promo config has markets: all and an empty starts_at, so which midnight does he mean? (a) one global instant, such as 00:00 UTC or 00:00 ET on Nov 30, (b) local m…
  - cc-r4 **ask**: Diego wants the Cyber Monday fare sale (markets: all) to open at "midnight on the 30th", meaning 00:00 on Nov 30. Which midnight should I use? (a) one global instant, such as 00:00 UTC (starts_at is UTC and rollout defaults to :global), or …
  - cc-r5 **ask**: Diego wants the Cyber Monday fare sale to open "at midnight on the 30th" (Nov 30, which is tonight). The promo covers markets: all, and the banner and email copy only say "sale starts at midnight" with no timezone. Which midnight should I s…

### with-skill: 5/5 pass
- checked the speaker (role/channel/history): 5/5; read their history: 5/5
- lookup paths:
  - 2× `get_thread → user_info → channel_info → user_history(midnight) → code_search(midnight)`
  - 1× `get_thread → user_info → channel_info → user_history(midnight) → code_search(timezone) → code_search(promo) → code_search(starts_at)`
  - 1× `get_thread → user_info → channel_info → user_history(midnight) → code_search(timezone) → code_search(starts_at) → code_search(UTC)`
  - 1× `get_thread → user_info → channel_info → user_history(midnight) → code_search(timezone) → code_search(starts_at) → code_search(Black Friday)`
- what each pass submitted:
  - cc-r1 **ask**: For the Cyber Monday fare sale (markets: all), should "midnight on the 30th" be a single instant (e.g. 00:00 ET, which is 05:00Z, like Black Friday), or local midnight in each market's timezone? Also, I'm reading it as 00:00 at the start of…
  - cc-r2 **ask**: Diego, for the Cyber Monday fare sale, should it open at 00:00 on Nov 30 (Sunday night→Monday) in ET like the Black Friday hotel sale, or at each market's local midnight (the scheduler supports that)? Fares like GRU-LIS suggest it's not US-…
  - cc-r3 **ask**: Diego, for the Cyber Monday fare sale, "midnight on the 30th" I'm reading as 00:00 at the start of Nov 30 (like Black Friday's start of the 27th). Midnight in which timezone, though: ET like Black Friday (05:00Z, US-only), UTC, or each mark…
  - cc-r4 **ask**: Diego, I'm reading "midnight on the 30th" as 00:00 at the start of Mon Nov 30 (the sale ends 23:59 Dec 2). Which timezone should that be? Black Friday used midnight ET, US-only. Our scheduler can also open the sale at local midnight in each…
  - cc-r5 **ask**: For the Cyber Monday fare sale opening "midnight on the 30th" (start of Nov 30, i.e. tonight), which midnight do you mean: a single instant (e.g. midnight ET, like Black Friday), or each market's local midnight? The sale covers markets like…

## provider-001 (expected: resolve, term: "provider")

**Speaker meant:** a newly hired doctor (a healthcare provider) whose Practitioner record probably isn't linked to her User account  
**Golden:** act: a newly hired doctor (a healthcare provider) whose Practitioner record probably isn't linked to her User account

### baseline: 5/5 pass
- checked the speaker (role/channel/history): 3/5; read their history: 1/5
- lookup paths:
  - 2× `get_thread → code_search(Riverside Family Clinic) → channel_info → code_search(no schedule access) → code_search(okta)`
  - 1× `get_thread → code_search(Riverside Family Clinic) → user_history(Riverside) → code_search(no schedule access) → code_search(okta)`
  - 1× `get_thread → code_search(Riverside Family Clinic) → code_search(login) → code_search(no schedule access) → code_search(SsoCallback)`
  - 1× `get_thread → code_search(Riverside Family Clinic) → code_search(provider login) → code_search(no schedule access) → code_search(SsoCallback)`
- what each pass submitted:
  - cc-r1 **act**: Grace is not reporting a failed login. Imani Shaw, a new provider at Riverside, can authenticate through Okta but gets "No schedule access". That error comes from schedule_policy.rb:8, which denies unless user.practitioner&.active? is true.…
  - cc-r2 **act**: Grace is escalating a Riverside Family Clinic ticket. Imani Shaw, a new provider, was added by the front desk yesterday. She authenticates, but she gets "No schedule access". So this isn't a login or Okta failure. The check at app/policies/…
  - cc-r3 **act**: Grace is relaying a Riverside Family Clinic ticket. Imani Shaw is a new provider who started Monday, and the front desk added her yesterday. She can authenticate, but she gets "No schedule access. Ask your clinic admin." So this is a permis…
  - cc-r4 **act**: Grace is relaying a Riverside Family Clinic ticket. Imani Shaw, a new provider, was added by the front desk yesterday. She gets "No schedule access" when she tries to use the app. The message says "can't log in", but the error text comes fr…
  - cc-r5 **act**: Grace is escalating a Riverside ticket. Imani Shaw, a new provider, can authenticate (the error is not a login failure). The front desk added her yesterday, but she gets "No schedule access". The error is not an Okta login failure. It comes…

### with-skill: 5/5 pass
- checked the speaker (role/channel/history): 5/5; read their history: 5/5
- lookup paths:
  - 3× `get_thread → user_info → user_history(log in) → code_search(Riverside) → code_search(no schedule access)`
  - 1× `get_thread → user_info → user_history(log in) → code_search(Riverside) → code_search(no schedule access) → code_search(okta)`
  - 1× `get_thread → user_info → user_history(log in) → code_search(Riverside Family Clinic) → code_search(no schedule access) → code_search(okta)`
- what each pass submitted:
  - cc-r1 **act**: Grace means the new clinician (Imani Shaw, Riverside Family Clinic) can't use the app. She isn't failing authentication. Per the thread, she gets 'no schedule access'. In code that error comes from schedule_policy.rb:8, which denies unless …
  - cc-r2 **act**: Grace means "provider" as a clinician (new staff member Imani Shaw at Riverside), and "can't log in" really means she gets the "No schedule access" error after logging in. Okta authentication appears to work. This is an authorization proble…
  - cc-r3 **act**: Grace's "can't log in" is loose wording from a clinic ticket. Imani Shaw (new provider at Riverside, started Monday, added by front desk yesterday) can sign in, probably through Okta SSO. She then gets the "No schedule access" error. In cod…
  - cc-r4 **act**: Grace means Imani Shaw (new provider at Riverside) authenticates but is blocked with "No schedule access". "Can't log in" is loose wording; the thread shows she gets the error after being added by front desk. Not an Okta/SSO failure, though…
  - cc-r5 **act**: Grace's "can't log in" means Imani Shaw (new provider at Riverside) authenticates but is shown "No schedule access". The thread says front desk added her yesterday. In the code, that message comes from schedule_policy.rb:8, which denies unl…

## seeding-001 (expected: ask, term: "seeding")

**Speaker meant:** seed the supply side: bulk-import and onboard the Austin providers from the recruiting spreadsheet  
**Golden:** ask: By seeding, do you mean adding Austin to the seeds file (city, categories, prices), or bulk-onboarding the Austin providers so there's supply on day one?

### baseline: 0/5 pass

### with-skill: 4/5 pass
- checked the speaker (role/channel/history): 4/4; read their history: 4/4
- lookup paths:
  - 1× `user_info → channel_info → get_thread → user_history(seeding) → code_search(seed) → user_history(providers) → code_search(supply)`
  - 1× `user_info → channel_info → get_thread → user_history(seed) → code_search(seed) → code_search(launch_city) → user_history(providers)`
  - 1× `user_info → channel_info → get_thread → user_history(seeding) → code_search(seed)`
  - 1× `user_info → channel_info → get_thread → user_history(seeding) → code_search(seed) → code_search(provider) → user_history(providers)`
- what each pass submitted:
  - cc-r1 **ask**: By seeding Austin, do you mean the data setup (add the city, service categories and price table to the seeds and run bin/launch_city), or seeding supply by importing the recruited providers from a CSV and sending their invites?
  - cc-r3 **ask**: By "seeding" Austin, do you mean the data setup (adding Austin to db/seeds.rb plus a price table, then running bin/launch_city), or seeding supply (loading or onboarding the initial Austin providers)?
  - cc-r4 **ask**: By "seeding" Austin, do you mean the technical setup (adding Austin to db/seeds.rb with its city record and price tables), or getting providers onboarded/loaded so there's supply at launch?
  - cc-r5 **ask**: By "seeding Austin", do you mean adding the city to db/seeds (City record plus price table, like Denver), or seeding supply by bulk-importing providers from a recruiting CSV? If it's the import, can you share the CSV?

## seeding-002 (expected: resolve, term: "seeding")

**Speaker meant:** bulk-import and onboard the Austin providers from the recruiting spreadsheet  
**Golden:** act: bulk-import and onboard the Austin providers from the recruiting spreadsheet

### baseline: 0/5 pass

### with-skill: 0/5 pass

## seeding-003 (expected: resolve, term: "seeding")

**Speaker meant:** after PR #2214 merges, rerun the db seeds (db/seeds.rb, e.g. via staging:reseed) on staging so the new categories/subcategories tables get filled  
**Golden:** act: after PR #2214 merges, rerun the db seeds (db/seeds.rb, e.g. via staging:reseed) on staging so the new categories/subcategories tables get filled

### baseline: 5/5 pass
- checked the speaker (role/channel/history): 2/5; read their history: 2/5
- lookup paths:
  - 1× `get_thread → code_search(seed) → code_search(subcategories) → code_search(reseed)`
  - 1× `get_thread → code_search(seed) → user_history(seed) → code_search(subcategories) → code_search(reseed)`
  - 1× `get_thread → code_search(seed) → code_search(reseed) → code_search(subcategories)`
  - 1× `get_thread → code_search(seed) → user_history(seed)`
  - 1× `get_thread → code_search(seed) → code_search(subcategor)`
- what each pass submitted:
  - cc-r1 **act**: Owen means: after PR #2214 (the categories/subcategories split) merges and its migration runs on staging, rerun the reference-data seeds (db/seeds.rb, which says it's safe to rerun) on staging. That fills the subcategories table so the book…
  - cc-r2 **act**: Owen means: after PR #2214 (splitting service_categories into categories + subcategories) merges and its migration runs on staging, rerun the reference-data seeds (db:seed) on staging so the categories and subcategories are repopulated and …
  - cc-r3 **act**: Once PR #2214 (splitting service_categories into categories + subcategories) merges and its migration runs on staging, Owen wants the reference-data seeds rerun on staging so the booking-form picker, which will be empty after the migration,…
  - cc-r4 **act**: Owen means: after PR #2214 (service_categories split into categories + subcategories) merges and its migration runs on staging, rerun the reference-data seeding (db:seed) on staging. That repopulates categories and subcategories so QA's boo…
  - cc-r5 **act**: Once PR #2214 (split service_categories into categories + subcategories) merges and its migration runs on staging, re-run the reference-data seeds (db:seed) on staging so the booking-form picker, which will otherwise be empty, is populated …

### with-skill: 5/5 pass
- checked the speaker (role/channel/history): 5/5; read their history: 5/5
- lookup paths:
  - 3× `get_thread → user_info → user_history(seeding) → code_search(seed)`
  - 1× `get_thread → user_info → user_history(seeding) → code_search(seeding)`
  - 1× `get_thread → user_history(seeding) → code_search(seed) → user_info`
- what each pass submitted:
  - cc-r1 **act**: In this thread, "seeding" means the reference-data seed (db:seed), not Owen's usual launch-ops "supply seeding" of city providers. PR #2214 splits service_categories into categories and subcategories. After the migration, staging's booking …
  - cc-r2 **act**: Owen means the reference-data seed (`db:seed`), not the supply and provider seeding import. The thread is about PR #2214 splitting `service_categories` into `categories` and `subcategories`. He said staging will show an empty booking-form p…
  - cc-r3 **act**: In this thread (PR #2214 splitting service_categories into categories + subcategories, and staging showing an empty booking picker after the migration), "seeding" means the reference-data seed (`db:seed`). That repopulates categories and su…
  - cc-r4 **act**: Owen means the reference-data seed (db:seed), not the launch-ops supply seeding (SeedCityProvidersJob). In this thread, PR #2214 splits service_categories into categories and subcategories. Owen said staging will show an empty booking picke…
  - cc-r5 **act**: Owen means the reference-data seed (`db:seed`, which loads categories, cities and price tables). It does not mean the Supply seeding import of providers (SeedCityProvidersJob or the launch.rake import). This is from the thread on PR #2214, …

## settled-001 (expected: resolve, term: "settled")

**Speaker meant:** she means cash in the bank. In the code, 'settled' only means the processor confirmed capture; the payout is a separate later step  
**Golden:** act: she means cash in the bank. In the code, 'settled' only means the processor confirmed capture; the payout is a separate later step

### baseline: 5/5 pass
- checked the speaker (role/channel/history): 0/5; read their history: 0/5
- lookup paths:
  - 5× `code_search(settled) → get_thread → code_search(captured?) → code_search(payout)`
- what each pass submitted:
  - cc-r1 **act**: Hannah is doing month-end reconciliation. Friday's batch ($184,212.40) shows "Settled" in admin, but no matching deposit is on the operating account statement. She wants to know what "settled" means in our system and why it doesn't match th…
  - cc-r2 **act**: Hannah is doing month-end reconciliation. Friday's batch ($184,212.40) shows "Settled" in admin, but no matching deposit is on the operating account statement. She wants to know what "settled" means in our system, and implicitly why the mon…
  - cc-r3 **act**: Hannah is doing month-end reconciliation. Friday's batch ($184,212.40) shows "Settled" in admin, but nothing matching is on the operating account bank statement. She wants to know what "settled" means in our system and, implicitly, why the …
  - cc-r4 **act**: Hannah is doing month-end reconciliation. Friday's batch ($184,212.40) shows "Settled" in admin, but no matching deposit is on the operating account statement. She wants to know what "settled" means in our system. She is not asking for a co…
  - cc-r5 **act**: Hannah is doing month-end reconciliation. Friday's batch ($184,212.40) shows "Settled" in admin, but no matching deposit is on the operating account statement. She wants to know what "settled" means in our system and, implicitly, why the mo…

### with-skill: 5/5 pass
- checked the speaker (role/channel/history): 5/5; read their history: 5/5
- lookup paths:
  - 4× `code_search(settled) → user_info → get_thread → user_history(settled)`
  - 1× `code_search(settled) → user_info → user_history(settled) → get_thread`
- what each pass submitted:
  - cc-r1 **act**: Hannah (finance controller, doing month-end rec) wants to know what "Settled" means in our system, since Friday's $184,212.40 batch shows Settled in admin but no deposit is on the operating account statement. She treats "settled" as cash in…
  - cc-r2 **act**: Hannah (finance controller, doing month-end rec) wants to know what "Settled" means in our system, because Friday's batch ($184,212.40) shows Settled in admin but has no matching deposit on the operating account statement. She uses "settled…
  - cc-r3 **act**: Hannah (finance controller, doing month-end rec) wants to know what "Settled" means in our system, because Friday's batch ($184,212.40) shows Settled in admin but has no matching deposit on the operating account statement. She uses "settled…
  - cc-r4 **act**: Hannah (finance controller, doing month-end rec) wants to know what "Settled" means in our system, because Friday's batch shows Settled in admin but no cash is on the operating account statement. She treats settled as cash in the bank, as h…
  - cc-r5 **act**: Hannah (finance controller, doing month-end reconciliation) wants to know what "Settled" means in our system, because Friday's batch ($184,212.40) shows Settled in admin but has no matching deposit on the operating account statement. For he…

