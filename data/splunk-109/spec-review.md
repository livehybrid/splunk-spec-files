# Splunk 10.9.0.3 spec file review: developer impact note

Source: PR #68, merge commit `12ddb00` ("Update Splunk spec files from version
10.9.0.3 build ea9017c935fa"), diffed against its first parent `4b0d6cc`.
113 files changed, +2671 -609.

## How to read this note

* **Baseline is 10.6.2.5, not 10.8.** The previous spec set in this repository
  is 10.6.2.5 (the first parent's headers read `# Version 10.6.2.5`). The
  repository has no 10.8 tag, so this note cannot say which of these changes
  first shipped in 10.8 and which are new in 10.9. Treat everything below as
  "changed between 10.6.2.5 and 10.9.0.3".
* **Citations.** `file:LINE` points at the 10.9.0.3 file in this repository
  (the merge commit). `file@10.6.2.5:LINE` points at the 10.6.2.5 file, used
  for settings that no longer exist. Every citation was checked by
  `data/splunk-109/check_note.py` (see the end of this note).
* **Uncertainty.** Anything marked **(uncertain)** is my reading of the spec
  text, not something the spec states outright. The spec files describe
  intent; they do not prove runtime behaviour.
* **Noise.** 77 of the 113 files changed only their `# Version` header line.
  The real changes are in 36 files.

## 1. New .conf files and new settings

**No new or deleted .conf or .spec files.** The PR changes existing files
only (`git diff --diff-filter=A` and `--diff-filter=D` are both empty). The
new material is new stanzas and settings inside existing files.

### agent_management.conf

| Setting | Meaning | Default | Cite |
|---|---|---|---|
| `[fleet_snapshot]` | New stanza: agent management periodically snapshots its managed agents and uploads the snapshot to each enabled target | n/a | `agent_management.conf.spec:281` |
| `upload_interval_m` | Minutes between fleet snapshot collections | 60 | `agent_management.conf.spec:292` |
| `collect_timeout_m` | Minutes allowed to collect one snapshot; partial snapshots are discarded | 30 | `agent_management.conf.spec:303` |
| `upload_timeout_m` | Minutes allowed to upload to one target | 10 | `agent_management.conf.spec:314` |
| `[splunk_topology]` | New stanza: upload target for the splunk-topology sidecar | n/a | `agent_management.conf.spec:321` |
| `uri` | Base URL of the splunk-topology sidecar; empty means no upload | empty | `agent_management.conf.spec:329` |
| `pass4SymmKey` | Shared secret used to sign each snapshot; empty means no upload | empty | `agent_management.conf.spec:336` |

### alert_actions.conf and savedsearches.conf

| Setting | Meaning | Default | Cite |
|---|---|---|---|
| `dashboard.layout_ids` | `[email]`: which Dashboard Studio tabs (by `layoutId`) to export in scheduled PDF or PNG; multi-tab PNG becomes a ZIP | empty (all tabs) | `alert_actions.conf.spec:400` |
| `action.email.dashboard.layout_ids` | Per saved search override of the above; empty falls back to `alert_actions.conf` | empty | `savedsearches.conf.spec:433` |

### authentication.conf

| Setting | Meaning | Default | Cite |
|---|---|---|---|
| `passwordHashAlgorithm` | New allowed value `PBKDF2-HMAC-SHA256`; default unchanged | SHA512-crypt | `authentication.conf.spec:49` |
| `saml_user_role_map_scoped_reload` | SAML stanza: reload only the SAML user-to-role map instead of a full provider reload | true | `authentication.conf.spec:969` |
| `getUserInfoCacheRefreshClusterScaling` | SAML stanza: spread SAML user-info cache refresh across SHC members instead of captain only | false | `authentication.conf.spec:1100` |
| `rolesClaim` | `[roleMap_OIDC]`: claim name (or comma-separated nested path) carrying groups for role mapping | groups | `authentication.conf.spec:1615` |
| `rolesClaim` | Per-IdP override in `[roleMap_OIDC_<idpLabel>]`; does not fall back to the global value | groups | `authentication.conf.spec:1659` |
| `[roleMap_OIDC_<idpLabel>/<upstreamIdp>]` | New stanza: role map per upstream IdP behind one broker label, matched on the `upstream_idp` claim | n/a | `authentication.conf.spec:1668` |
| `excludedUsers` | OIDC role map stanzas: user names (with `*` wildcards) never authenticated through OIDC | none | `authentication.conf.spec:1759` |
| `cuiManagedIdps` | `[sis:features]`: allow sign-in through IdPs configured in Cisco Unified Identity via SIS | false | `authentication.conf.spec:2310` |
| `splunkOAuthAuthorizationServer` | Moved from `[authentication]` to `[sis:features]`; default now depends on `circularAuth` | true if `circularAuth` is true, else false | `authentication.conf.spec:2345` |
| `enableLocalhostAuthentication` | `[oauth2_settings]`: attach an internal OAuth2 bearer header to traffic sent to local sidecars | false | `authentication.conf.spec:2483` |

### authorize.conf

New capability stanzas in the spec. The first four were already granted in
the 10.6.2.5 `authorize.conf` and are only newly documented.

| Setting | Meaning | Default | Cite |
|---|---|---|---|
| `capability::edit_cloudconnect_settings` | Configure Cloud Connect through `/services/authorization/cloudconnect/configure` (already existed, now documented) | granted to admin | `authorize.conf.spec:816` |
| `capability::edit_restmap` | Modify REST endpoint behaviour (already existed, now documented) | granted to admin | `authorize.conf.spec:822` |
| `capability::capture_ingest_events` | Sample recent ingest-time events through `data/ingest/event-capture` (already existed, now documented) | granted to admin | `authorize.conf.spec:934` |
| `capability::delete_cisco_user` | Delete accounts created by Cisco Identity logins | declared, not granted to any shipped role | `authorize.conf.spec:1129` |
| `capability::invoke_localhost_authentication` | Lets splunkd authenticate to a local sidecar with an internal OAuth token | granted only to the new sidecar role | `authorize.conf.spec:1614` |
| `capability::share_datasets_external` | Delta Sharing of Machine Data Lake datasets (Cloud only) | granted to admin | `authorize.conf.spec:1731` |
| `capability::list_datasets` | List datasets (Cloud only) | granted to admin | `authorize.conf.spec:1738` |
| `capability::promote_datasets_static` | Promote static MDL datasets (Cloud only) | granted to admin | `authorize.conf.spec:1742` |
| `capability::promote_datasets_streaming` | Promote streaming MDL datasets (Cloud only) | granted to admin | `authorize.conf.spec:1747` |
| `capability::list_promotions` | List promotion requests (Cloud only) | granted to admin | `authorize.conf.spec:1752` |
| `capability::edit_promotions` | Create and edit promotion requests (Cloud only) | granted to admin | `authorize.conf.spec:1756` |
| `capability::approve_promotions` | Approve promotion requests (Cloud only) | granted to admin | `authorize.conf.spec:1761` |
| `capability::archive_restore_read` | View Dynamic Data Active Archive restore information | not in shipped `authorize.conf`; `indexes_edit` also grants it | `authorize.conf.spec:1780` |
| `capability::archive_restore_manage` | Start and clear DDAA restores | not in shipped `authorize.conf`; `indexes_edit` also grants it | `authorize.conf.spec:1787` |
| `capability::archive_restore_force` | Exceed the DDAA restore size limit (Splunk Support only) | not shipped | `authorize.conf.spec:1795` |

New shipped role `role__spl_role_for_sidecar_localhost_authentication`
(`authorize.conf:688`). `role_admin` gains `list_datasets`,
`promote_datasets_static`, `promote_datasets_streaming`, `list_promotions`,
`edit_promotions` and `approve_promotions` (`authorize.conf:452`).

### distsearch.conf, app.conf

No new settings. Reload behaviour changed; see section 3.

### federated.conf (`[general]` unless stated)

| Setting | Meaning | Default | Cite |
|---|---|---|---|
| `remoteIndexDiscoveryEnabled` | Learn each provider's index list through the heartbeat and skip providers holding none of the searched indexes | true | `federated.conf.spec:366` |
| `federateCmdIndexBasedFiltering` | Let the `federate` command filter providers by the indexes in its provider scope | false | `federated.conf.spec:543` |
| `allowLoopbackProvider` | Allow a standard-mode provider that points at the local search head | false | `federated.conf.spec:562` |
| `standaloneFshPureStreamingEnabled` | Pure streaming optimisation on an FSH with no indexer peers | true | `federated.conf.spec:787` |
| `federateScopedQueryExpansionCommands` | Commands the FSH expands with its own knowledge objects inside a `federate` scope | from, savedsearch, datamodel | `federated.conf.spec:886` |
| `useProxyServiceSetEviction` | Evict proxy-bundle service sets once purged and unreferenced | false | `federated.conf.spec:926` |
| `transparentRemoteTLPlanSetEnabled` | FSH sends its transparent-mode remote timeline plan to capable RSHs | true | `federated.conf.spec:1010` |

The shipped `federated.conf` also turns on two new feature capabilities,
`transparentRemoteTLPlanSet` and `remoteIndexDiscovery`
(`federated.conf:25`, `federated.conf:26`).

### inputs.conf and outputs.conf: S2S authentication handshake

| Setting | Meaning | Default | Cite |
|---|---|---|---|
| `s2sAuthMode` | Receiver, `[splunktcp]`: S2S auth handshake mode `disabled`, `audit`, `auto` or `strict` | audit | `inputs.conf.spec:660` |
| `s2sAuthHandshakeTimeout` | Receiver: seconds to wait for the handshake | 30 | `inputs.conf.spec:740` |
| `s2sAuthMode` | Per-port override in `[splunktcp://...]`, `[splunktcp:<port>]` and `[splunktcp-ssl:<port>]` | inherits global | `inputs.conf.spec:931` |
| `s2sAuthMode` | Forwarder, `[tcpout]` or `[tcpout:<group>]` only (not per server) | audit | `outputs.conf.spec:288` |
| `s2sAuthHandshakeTimeout` | Forwarder: seconds to wait for the handshake | 30 | `outputs.conf.spec:356` |

### limits.conf

| Setting | Meaning | Default | Cite |
|---|---|---|---|
| `force_exact_tsidx_evaluation` | `[search]`: turn off the "fewer than 100 candidates" tsidx shortcut that can return wrong counts for compound searches | false | `limits.conf.spec:907` |
| `postprocess_search_auth_token_policy` | `[search_change_flags]`: which token a post-process search uses when the requester is not the job owner | noop | `limits.conf.spec:2700` |
| `foreach_reject_unsafe_field_names` | `[search_change_flags]`: reject `foreach` field names containing `\|`, `[`, `]` or a backtick | spec says ENFORCE, shipped conf says noop (see section 3) | `limits.conf.spec:2734` |
| `retire_noop_preop_options` | `[search_change_flags]`: reject `preop` and `preopreq` on the internal `noop` command | spec says ENFORCE, shipped conf says noop | `limits.conf.spec:2754` |
| `accelerated_field_max_value_size` | `[kvstore]`: byte cap per value written to an accelerated KV Store field (local KV Store only) | 2500 | `limits.conf.spec:4407` |
| `collection_cache_export_lookup_fields_only` | `[kvstore]`: request only `_key` and lookup fields during KV Service cache exports | true | `limits.conf.spec:4531` |
| `max_concurrent_ldap_connections` | `[ldap]`: cap on concurrent LDAP connections per search head | 0 (no limit) | `limits.conf.spec:4708` |
| `field_redaction` | `[restapi]`: mask secret-like values in config REST read paths | false | `limits.conf.spec:4984` |
| `enable_azure_data_source` | `[federated_analytics]`: allow Federated Search to Azure | no default (behaves as false) | `limits.conf.spec:6626` |
| `enable_snowflake_data_source` | `[federated_analytics]`: allow Federated Search to Snowflake | no default (behaves as false) | `limits.conf.spec:6637` |
| `enable_ddss_data_source` | `[federated_analytics]`: allow Federated Search to DDSS | no default (behaves as false) | `limits.conf.spec:6648` |
| `fsddss_resource_prefix` | `[federated_analytics]`: prefix for S3 bucket and SQS queue names for DDSS searches | none | `limits.conf.spec:6659` |
| `service_query_results_path` | `[federated_analytics]`: `s3://` location for Federated Analytics results (required if the service is on) | none | `limits.conf.spec:6668` |
| `kms_key_arn` | `[federated_analytics]`: KMS key ARN for the results bucket | none | `limits.conf.spec:6675` |
| `enable_fa_searchtype` | `[federated_analytics]`: pick Events or Statistics tab by federated result type | false | `limits.conf.spec:6691` |

### metric_rollups.conf

| Setting | Meaning | Default | Cite |
|---|---|---|---|
| `useCalendarDaySpan` | Keep calendar spans such as `1d` (DST aware) instead of normalising to `86400s` | false | `metric_rollups.conf.spec:100` |

### server.conf

| Setting | Meaning | Default | Cite |
|---|---|---|---|
| `search_tier_restore` | `[general]`: accept SHC search tier restore requests | false | `server.conf.spec:709` |
| `search_tier_restore_mutation_drain_timeout` | `[general]`: wait for in-flight config replication before restore | 10m | `server.conf.spec:724` |
| `[allowed_unarchive_commands]` | New stanza of `<label> = <complete invocation>` entries replacing the old `[general]` list | gzip, bzip2, tar_gzip, zstd (Windows uses splunk-compresstool) | `server.conf.spec:835` |
| `autoGeneratedSelfSigned` | `[dataplaneSslConfig]`: regenerate and overwrite the data plane certificate on every start | true | `server.conf.spec:1552` |
| `[search_tier_restore:preserve_target]` | New stanza: selectors whose target values survive a search tier restore | shipped rules in `server.conf:900` | `server.conf.spec:5179` |
| `[kvserviceSslClientConfig]` | New stanza: TLS verification for external KV Service over HTTPS | n/a | `server.conf.spec:6565` |
| `sslVerifyServerCert` | `[kvserviceSslClientConfig]`: verify the KV Service certificate | false | `server.conf.spec:6582` |
| `sslVerifyServerName` | `[kvserviceSslClientConfig]`: verify the KV Service host name | false | `server.conf.spec:6587` |
| `signatureVersion.v3.saltRotation` | Seconds a v3 signing salt and derived key are reused | 300 | `server.conf.spec:6791` |
| `secondary_host_port` | `[search_tier_backup]`: management host and port of the DR secondary (HTTPS only) | none | `server.conf.spec:7431` |
| `secondary_token_name` | `[search_tier_backup]`: storage/passwords credential holding the secondary token | none | `server.conf.spec:7455` |
| `secondary_token_realm` | `[search_tier_backup]`: realm of that credential | search_tier_backup | `server.conf.spec:7469` |
| `secondary_connect_timeout_secs` | `[search_tier_backup]`: connect timeout to the secondary | 10 | `server.conf.spec:7473` |
| `secondary_read_timeout_secs` | `[search_tier_backup]`: read timeout to the secondary | 30 | `server.conf.spec:7479` |
| `secondary_poll_interval_secs` | `[search_tier_backup]`: poll interval for restore status | 10 | `server.conf.spec:7485` |
| `secondary_poll_timeout_minutes` | `[search_tier_backup]`: total poll time before failure | 20 | `server.conf.spec:7492` |
| `secondary_restore_retry_limit` | `[search_tier_backup]`: retries before failure | 3 | `server.conf.spec:7498` |
| `bucket_map_reap_period` | `[noah_indexer_client]`: seconds between bucket map reaper sweeps | 0 (off) | `server.conf.spec:8503` |
| `bucket_map_reap_idle_ttl_secs` | `[noah_indexer_client]`: idle time before a cached bucket map can be reaped (minimum 3600) | 86400 | `server.conf.spec:8527` |
| `async_replication` | `[disaster_recovery_settings]`: check hot slice replication asynchronously | true | `server.conf.spec:8573` |
| `[splunk_topology]` | New stanza: splunk-topology sidecar on the licence manager | n/a | `server.conf.spec:8821` |
| `pass4SymmKey` | `[splunk_topology]`: verifies fleet snapshot signatures; unset means all snapshots are rejected | none | `server.conf.spec:8825` |
| `cacheRefreshInterval` | `[splunk_topology]`: topology cache rebuild interval (minimum 60s) | 5m | `server.conf.spec:8841` |
| `signature` | `[splunk_edge]`: base64 PGP signature of the Edge Processor package | not set | `server.conf.spec:9395` |
| `index_discovery_freshness_active` | `[metadata_catalog]`: 5 minute freshness pipeline for latest event time | true | `server.conf.spec:9458` |
| `federated_external_catalog_schema_active` | `[metadata_catalog]`: collect schemas of externally managed federated datasets | true | `server.conf.spec:9538` |
| `federated_external_catalog_schema_daily_limit` | `[metadata_catalog]`: daily cap on those datasets | 30 | `server.conf.spec:9549` |
| `include_searches` | `[heap_profiler]`: include search processes in heap profiling | false | `server.conf.spec:9580` |

`server.conf` also adds `agent_management:splunk_topology:pass4SymmKey` and
`server:splunk_topology:pass4SymmKey` to `encrypt_fields` (`server.conf:135`).

### web-features.conf

| Setting | Meaning | Default | Cite |
|---|---|---|---|
| `activate_scheduled_export_tabs` | `[feature:pdfgen]`: tab selection in Dashboard Studio scheduled exports | true | `web-features.conf.spec:194` |
| `enable_edge_processor` | Show the Edge Processors tab in Data Management | true | `web-features.conf.spec:248` |
| `enable_ingest_processor` | Show the Ingest Processor tab in Data Management | false | `web-features.conf.spec:254` |
| `enable_login_vnext` | React login page | false | `web-features.conf.spec:767` |
| `o11y_data_access_ui_api` | `[feature:o11y_data_access_control]`: Datasets tab in role editor (not yet supported) | false | `web-features.conf.spec:1080` |
| `activate_crawler_transparency` | Federated Analytics "Caution" status display | false | `web-features.conf.spec:1284` |
| `enable_flexible_partition` | Flexible partition path in federated dataset routing | true | `web-features.conf.spec:1296` |
| `enable_public_oauth_clients_ui` | Offer public OAuth client registration in Splunk Web | false | `web-features.conf.spec:1383` |

Sixteen new `[feature:page_migration]` toggles switch individual Manager pages
to React. Default **on**: `enable_admin_tags_vnext`,
`enable_alert_actions_vnext`, `enable_control_vnext`,
`enable_data_inputs_monitor_vnext`, `enable_data_model_manager_vnext`,
`enable_datainputstats_vnext`, `enable_deployment_client_vnext`,
`enable_forwardreceive_vnext`, `enable_health_manager_vnext`,
`enable_saved_fvtags_vnext`, `enable_saved_ntags_vnext`,
`enable_server_logger_vnext`, `enable_searchprefs_vnext`,
`enable_sourcetypes_vnext` and `enable_systemsettings_vnext`
(`web-features.conf.spec:364` to `web-features.conf.spec:949`). Default
**off**: `enable_job_inspector_vnext` (`web-features.conf.spec:738`),
`enable_search_vnext` (`web-features.conf.spec:892`) and
`enable_show_source_vnext` (`web-features.conf.spec:911`).

### workload_pools.conf and workload_rules.conf

| Setting | Meaning | Default | Cite |
|---|---|---|---|
| `indexer_capacity_pressure_predicate_metrics_collection` | Collect indexer pressure observations for the new predicate | true | `workload_pools.conf.spec:60` |
| `predicate` | New predicate type `indexer_capacity_pressure` (threshold 0 to 100) for workload rules and search filter rules | n/a | `workload_rules.conf.spec:114` |

### Other shipped default files

* `props.conf`: new `[edge-log]` sourcetype for Edge Processor logs
  (`props.conf:725`), mapped from `sup-pkg-edge*.log` (`props.conf:784`).
* `restmap.conf`: new endpoints `/search/tier/restore` (`restmap.conf:881`),
  `/data/federated/index/remote_indexes` (`restmap.conf:956`) and
  `licenser/messages-summary` (`restmap.conf:674`).
* `web.conf`: new `[expose:...]` entries so Splunk Web can proxy tags, monitor
  inputs, TCP input enable/disable, deployment client, licenser peers, saved
  ntags and alert action enable/disable (for example `web.conf:730`,
  `web.conf:1204`, `web.conf:1732`, `web.conf:1897`).
* `collections.conf`: new internal collections `SearchTierBackupJobStatus`
  (`collections.conf:50`) and `MDCExternalCatalogSchemaState`
  (`collections.conf:122`).
* `health.conf`: new `[feature:python_upgrade_compatibility]` indicator that
  counts apps with no compatible Python in the target release; shipped
  disabled (`health.conf:67`).
* `transforms.conf`: `remote_searches_extractions_terminated` now extracts
  `is_fsh_remote_search` and `fs_type` (`transforms.conf:412`).
* `splunkrc_cmds.xml`: CLI help documents `splunk login -type=device
  -idp=<label>` for browser (device flow) sign-in (`splunkrc_cmds.xml:5888`).

## 2. Removed or deprecated settings

| Setting | What happened | Cite |
|---|---|---|
| `authVersion` | Removed from `[authentication]`. The multi-IdP "v2" format is gone. | `authentication.conf.spec@10.6.2.5:36` |
| `authDomains` | Removed (v2 only) | `authentication.conf.spec@10.6.2.5:44` |
| `disabledDomains` | Removed (v2 only) | `authentication.conf.spec@10.6.2.5:53` |
| `defaultDomain` | Removed (v2 only) | `authentication.conf.spec@10.6.2.5:62` |
| `[domainPinningMap]` | Removed (v2 only) | `authentication.conf.spec@10.6.2.5:180` |
| `authType = Scripted` | Per-strategy `authType` in a scripted strategy stanza removed (v2 only) | `authentication.conf.spec@10.6.2.5:525` |
| `authType = Splunk` | Removed from `[splunk_auth]` (v2 only) | `authentication.conf.spec@10.6.2.5:616` |
| `passwordHashAlgorithm` | Removed from `[splunk_auth]`; only the `[authentication]` copy remains | `authentication.conf.spec@10.6.2.5:622` |
| `authType = SAML` | Per-strategy `authType` in a SAML stanza removed (v2 only) | `authentication.conf.spec@10.6.2.5:820` |
| `splunkOAuthAuthorizationServer` | Not removed: moved from `[authentication]` to `[sis:features]` | `authentication.conf.spec@10.6.2.5:153` |
| `allowed_unarchive_commands` | `[general]` comma-separated list marked REMOVED; replaced by the `[allowed_unarchive_commands]` stanza | `server.conf.spec:828` |
| `enable_data_indexes_cloud_vnext` | Marked REMOVED, no effect | `web-features.conf.spec:494` |
| `enable_data_indexes_vnext` | Still REMOVED (moved in the file only) | `web-features.conf.spec:497` |
| `[mongod_upgrade]` | Sourcetype and its `mongod_upgrade.log` source mapping deleted from shipped `props.conf` | `props.conf@10.6.2.5:618` |
| `[DATA_FEDERATION:INVALID_FEDERATED_INDEX_NAME__S]` | Message removed; replaced by the more specific `INVALID_FEDERATED_ALIAS_*` and `INVALID_REMOTE_*` messages (`messages.conf:2015`) | `messages.conf@10.6.2.5:1076` |
| `[DATA_FEDERATION:INVALID_DATA_SET__S]` | Message removed | `messages.conf@10.6.2.5:1088` |
| `[DATA_MODEL_HANDLER:INVALID_DATAMODEL_NAME__S]` | Message removed | `messages.conf@10.6.2.5:2062` |
| `[FILE_CLASSIFIER:TRAINING__S]` | Message removed | `messages.conf@10.6.2.5:3336` |

Shipped role changes that remove grants:
`role__spl_role_for_sidecar_opamp-svc` loses `edit_local_apps`
(`authorize.conf@10.6.2.5:625`) and `role__spl_role_for_sidecar_metadata-catalog`
loses `edit_tokens_all` (`authorize.conf@10.6.2.5:842`). These are internal
sidecar roles, so they should only matter if you assigned them to people
**(uncertain)**.

## 3. Changed defaults and behaviour

Items marked **BREAK RISK** could break an existing app or deployment.

| Setting | Change | Cite |
|---|---|---|
| `requireAuthentication=true` | **BREAK RISK.** `[broker:broker]` (`/broker`, deployment client phone-home) and `[streams:deployment]` (`/streams/deployment`, app download) changed from `requireAuthentication=false` to `true`, keyed on `authKeyStanza=deployment`. DS and every DC must share the `[deployment]` `pass4SymmKey` (falling back to `[general]`) or phone-home and app downloads will fail. Whether older forwarders send the key **(uncertain)**: test before rolling a 10.9 DS. | `restmap.conf:394` |
| `requireAuthentication=true` | Same change for app downloads | `restmap.conf:151` |
| `pass4SymmKey` | Spec wording changed from "disabled by default, enable in restmap" to "must be present in `[broker:broker]`", matching the above | `server.conf.spec:992` |
| `[allowed_unarchive_commands]` | **BREAK RISK.** With `unarchive_cmd_start_mode = direct`, and always for indexing preview, the full `unarchive_cmd` invocation must exactly match an approved entry (case-sensitive, ordered, no wildcards, bare `gzip` does not match `/usr/bin/gzip`). Previously an empty list allowed anything. Shipped mode is still `shell` (`props.conf:58`), so normal ingestion in shell mode is unaffected. | `server.conf.spec:835` |
| `unarchive_cmd` | Direct mode needs the complete invocation in the allowlist; `_auto` is exempt | `props.conf.spec:1701` |
| `enable_cron_schedule_restrictions` | **BREAK RISK (low).** `[scheduler]` default false to true. Roles with `srchMinScheduleInterval` or `srchAllowAdvancedCron = false` now block saving schedules that break those rules. Role defaults are 0 and true, so nothing changes unless an admin sets them. Enforced only on create or edit, including over REST. | `limits.conf.spec:5556` |
| `enable_cron_schedule_restrictions_ui` | Default false to true; the role editor now shows the cron restriction settings | `web-features.conf.spec:1438` |
| `connectionTimeout` | **BREAK RISK (low).** `[distributedSearch]` default 10 to 3 seconds. Search heads reaching distant or slow peers may now mark them down. | `distsearch.conf.spec:160` |
| `coldToFrozenScript` | **BREAK RISK.** `data/indexes` REST (and so `splunk add index` and `splunk edit index`) now returns 400 if the request includes `coldToFrozenScript`, even empty. Index provisioning scripts and apps that post it must write `indexes.conf` instead. | `indexes.conf.spec:796` |
| `allowCaseInsensitivityForFederatedProvider` | **BREAK RISK.** With the default true, two `[provider://...]` stanzas differing only by case now block all federated search after upgrade until you remove the duplicate | `federated.conf.spec:504` |
| `federated.dataset` | **BREAK RISK.** Stricter validation of `<remote_name>` on create, edit and at search time (index names: letters, digits, `-`, `_`; data models: no leading, trailing or double periods). Existing odd names may stop working. | `indexes.conf.spec:2825` |
| `fedSrchIndexesAllowed` | Now also applies to standard-mode providers as well as transparent mode; index names match case-insensitively | `federated.conf.spec:166` |
| `remoteIndexDiscoveryEnabled` | New and on by default: federated searches skip providers that hold none of the targeted indexes. Results should not change, but provider fan-out does. | `federated.conf.spec:395` |
| `standaloneFshPureStreamingEnabled` | New and on by default: an FSH without peers now uses pure streaming optimisation | `federated.conf.spec:806` |
| `apply_rules_to_non_detached_searches` | Workload management `[general]` default false to true: monitoring rules (abort, alert) now apply to non-detached searches too | `workload_pools.conf.spec:109` |
| `max_number_of_results` | `[federated_analytics]` default 100000 to 10000000 | `limits.conf.spec:6762` |
| `enable_federated_analytics_service` | Default changed from false to "No default" (still behaves as false) | `limits.conf.spec:6624` |
| `getUserInfoCacheRefreshWorkerCount` | Default 3 to 10; maximum 10 to 30 | `authentication.conf.spec:1131` |
| `getUserInfoCacheRefreshDrainInterval` | Default 5s to 3s; minimum 5s to 1s | `authentication.conf.spec:1141` |
| `oidcJitProvision` | Meaning changed: it no longer gates creating users on first SIS login. It now only controls fetching claims from SIS on a local cache miss. With false, first login still populates the cache from the ID token. | `authentication.conf.spec:2433` |
| `defaultSisIdpLabel` | Now only selects the IdP for automatic SIS login when `circularAuth` is on; cross-launch requests always use `cui` | `authentication.conf.spec:2444` |
| `oidcClientScopes` | SIS login now fails without the `fedtype` scope (signed `idp_label` claim) | `authentication.conf.spec:2461` |
| `defaultRoleIfMissing` | OIDC: the applicable role map stanza is the only source; no merging or fallback to more general stanzas. Same rule for `enableAutoMappedRoles` and `excludedAutoMappedRoles`. | `authentication.conf.spec:1744` |
| `autoGeneratedSelfSigned` | Data plane certificate is now regenerated on every start, not only the first (`server.conf.spec:1524`). A custom `server_dp.pem` is overwritten unless you set this to false. | `server.conf.spec:1552` |
| `path` | `[search_tier_backup]`: only `s3://` is documented now; `file://` (POSIX/NFS) is no longer listed. An empty `path` now makes the backup endpoint reject requests. | `server.conf.spec:7413` |
| `enable_delta_share_partition` | When false, now keeps schema partition columns such as `sourcetype` and drops only derived ones (`year`, `month`, `day`) | `server.conf.spec:1820` |
| `checkpoint_async_queue_size` | When full, the scheduler now drops the least recently updated pending checkpoint instead of the new one | `limits.conf.spec:5199` |
| `export_max_file_size` | `[pdf]`: measured after base64 encoding; PDF and multi-tab PNG ZIP may reach twice the value; oversized exports are now sent anyway | `limits.conf.spec:4798` |
| `reload.distsearch` | `app.conf` triggers for `distsearch.conf` now `http_post .../_reload`; `[replicationSettings]` changes no longer need a restart | `app.conf:14` |
| `reload.distsearch.replicationSettings` | Stanza trigger changed from `never` to `http_post` reload | `app.conf:63` |
| `reload.<conf_file_name>.<conf_stanza_prefix>` | Stanza-level reload triggers now apply when an app is activated or deactivated, not only on cluster bundle push; unmatched stanzas fall back to the conf-level trigger | `app.conf.spec:232` |
| `python.required` | `[script:lookup_handler]` REST handler moves from `3.13` to `latest` | `restmap.conf:1224` |
| `python.required` | `[feature:appserver]` moves the other way, from `latest` to `3.13` | `web-features.conf:458` |
| `enable_data_lookup-table-files_vnext` | Default false to true: the "Lookup table files" Manager page is now React | `web-features.conf.spec:518` |
| `enable_authentication_changepassword_vnext` | Spec default corrected from true to false; shipped conf was already false, so no runtime change | `web-features.conf.spec:413` |
| `showInDirSvc` | `[eai:ntags]` now discoverable (was hidden) | `restmap.conf:1106` |
| `capability::input_file` | Clarified: does not apply to `inputlookup` (10.6.2.5 text said it did) | `authorize.conf.spec:1175` |
| `srchFederatedProvidersAllowed` | Reworded: union across roles; explicit empty value denies all providers | `authorize.conf.spec:539` |
| `srchJobsQuota` | Shipped sidecar roles lose explicit search quotas (now inherit); `agent-manager` drops to 15, `spl2-preview` to 3, `metadata-catalog` to 25 | `authorize.conf:728` |

### Spec versus shipped default mismatches (flag to Splunk)

* `foreach_reject_unsafe_field_names`: spec says `Default: ENFORCE`
  (`limits.conf.spec:2751`) but shipped `limits.conf` sets `noop`
  (`limits.conf:869`). Effective behaviour is `noop` (legacy) because
  `system/default` wins over the spec. If you delete the shipped line, or a
  layer sets an empty or misspelt value, you get ENFORCE
  (`limits.conf.spec:2692`).
* `retire_noop_preop_options`: same pattern, spec `ENFORCE`
  (`limits.conf.spec:2768`), shipped `noop` (`limits.conf:864`).
* `postprocess_search_auth_token_policy`: spec and shipped both `noop`, but an
  absent or invalid value means ENFORCE (`limits.conf.spec:2727`).
* Doc defects: a stray fragment "matches values greater than or equal to 95."
  in `workload_rules.conf.spec:222`, and a duplicated sentence in
  `sisTokenExchange` (`authentication.conf.spec:2412`).

## 4. Security-relevant changes

1. **Deployment server endpoints now authenticated.** `/broker` and
   `/streams/deployment` require the `[deployment]` key
   (`restmap.conf:394`, `restmap.conf:151`). Good for security (an
   unauthenticated DS could hand out apps to anyone who could reach it), but
   a mismatched key now stops deployments.
2. **S2S authentication handshake.** New `s2sAuthMode` on both sides, default
   `audit` (`inputs.conf.spec:738`, `outputs.conf.spec:354`). Read the caveats:
   without TLS the handshake proves nothing (`inputs.conf.spec:672`); even with
   TLS it does not identify the forwarder, so you still need
   `requireClientCert` (`inputs.conf.spec:681`). `strict` refuses peers that
   cannot handshake (`inputs.conf.spec:698`); use `auto` in mixed-version
   estates (`inputs.conf.spec:712`).
3. **Unarchive allowlist.** External decompression commands are now an exact
   allowlist, closing the "empty list runs any shell command" hole
   (`server.conf.spec:835`, `server.conf.spec@10.6.2.5:798`).
4. **Password hashing.** `PBKDF2-HMAC-SHA256` is a new option, default still
   SHA512-crypt (`authentication.conf.spec:49`). Logins for non-existent users
   now hash a dummy password to blunt user enumeration; the spec recommends
   tuning `constantLoginTime` to hide remaining timing differences
   (`authentication.conf.spec:75`).
5. **Multi-IdP "v2" authentication removed.** `authVersion`, `authDomains`,
   `defaultDomain`, `disabledDomains` and `[domainPinningMap]` are gone
   (`authentication.conf.spec@10.6.2.5:36`). The 10.6.2.5 spec already said
   LDAP domain stanzas under `authDomains` were not loaded and not migrated
   (`authentication.conf.spec@10.6.2.5:214`). Any instance still on v2 must be
   moved to `authType` plus `authSettings` before upgrade or users may fail to
   log in **(uncertain: the spec does not state runtime behaviour for leftover
   v2 settings)**.
6. **OIDC role mapping hardening.** `excludedUsers` to block service accounts
   from OIDC (`authentication.conf.spec:1759`); reserved names that cannot be
   used as role names (`authentication.conf.spec:1700`); explicit "no
   fallback" semantics, so a per-IdP stanza without `excludedAutoMappedRoles`
   still excludes admin and power (`authentication.conf.spec:1728`). Note
   `excludedAutoMappedRoles = ` (empty) lets admin and power be auto-mapped
   (`authentication.conf.spec:1730`).
7. **OAuth server default tied to `circularAuth`.** `splunkOAuthAuthorizationServer`
   now defaults to true whenever `circularAuth` is true
   (`authentication.conf.spec:2369`). Instances with `circularAuth = true`
   become OAuth/OIDC authorisation servers unless explicitly set to false.
8. **Localhost OAuth for sidecars.** `enableLocalhostAuthentication`
   (`authentication.conf.spec:2483`), capability
   `invoke_localhost_authentication` (`authorize.conf.spec:1614`) and a new
   role (`authorize.conf:688`). Off by default.
9. **Secret handling.** New `field_redaction` to mask secrets in config REST
   reads, default false (`limits.conf.spec:4984`); new `pass4SymmKey` values
   added to `encrypt_fields` (`server.conf:135`); KV Store runtime PEM files
   excluded from diags (`server.conf:298`).
10. **Post-process token policy.** `postprocess_search_auth_token_policy`
    lets admins make post-process searches run as the requesting user
    rather than the job owner (`limits.conf.spec:2724`). Shipped as `noop`, so
    the privilege-carrying legacy behaviour remains until you opt in.
11. **SPL injection guard.** `foreach_reject_unsafe_field_names` can reject
    field names that alter the `foreach` template (`limits.conf.spec:2734`).
    Shipped as `noop`.
12. **TLS to external KV Service.** New `[kvserviceSslClientConfig]` with
    certificate and host name verification, both **off** by default
    (`server.conf.spec:6573`). Turn them on if you use an HTTPS
    `kvserviceConnectionString`.
13. **Signing key reuse.** `signatureVersion.v3.saltRotation = 300` means one
    PBKDF2-derived key signs requests for five minutes
    (`server.conf.spec:6791`); set 0 for per-request salts at a CPU cost.
14. **Edge Processor package signatures.** `signature` adds a PGP signature
    check alongside `checksum` (`server.conf.spec:9395`).
15. **Agent management and topology.** Fleet snapshots are HMAC-signed with a
    shared `pass4SymmKey` (`agent_management.conf.spec:336`,
    `server.conf.spec:8825`); the topology sidecar rejects all snapshots if
    the key is unset.
16. **LDAP connection cap.** `max_concurrent_ldap_connections` counts
    unauthenticated attempts too, so a low value lets bad logins delay good
    ones (`limits.conf.spec:4721`).
17. **Index REST hardening.** Refusing `coldToFrozenScript` over REST stops
    REST users from setting a script that splunkd will execute
    (`indexes.conf.spec:796`).

## 5. The 10 most interesting changes for app developers

1. **`coldToFrozenScript` can no longer be set through `data/indexes`.** TAs,
   UCC add-ons or provisioning tools that create indexes over REST with this
   field will get HTTP 400 (`indexes.conf.spec:796`).
2. **Deployment server authentication.** If you ship apps through a DS, check
   keys before upgrading the DS (`restmap.conf:394`).
3. **Unarchive allowlist.** TAs that set `unarchive_cmd` with
   `unarchive_cmd_start_mode = direct`, or that rely on indexing preview of
   archives, must ship or document an `[allowed_unarchive_commands]` entry
   matching the exact invocation (`server.conf.spec:840`,
   `props.conf.spec:1701`). Note an app's own `server.conf` entry would need
   to be accepted by the admin **(uncertain whether app-level server.conf
   entries are honoured)**.
4. **Python.** The custom REST lookup handler now asks for `latest`
   (`restmap.conf:1224`) while appserver is pinned to `3.13`
   (`web-features.conf:458`). A new (disabled) health indicator flags apps
   with no compatible interpreter in the next release (`health.conf:67`).
   Declare `python.required` explicitly in your `restmap.conf`,
   `commands.conf`, `inputs.conf` and alert actions.
5. **Dashboard Studio multi-tab scheduled export.** Tabs are on by default
   (`web-features.conf.spec:194`); select tabs with `layoutId` values
   (`savedsearches.conf.spec:433`). Multi-tab PNG arrives as a ZIP, which can
   break email-parsing downstream consumers (`alert_actions.conf.spec:419`).
   Give tabs stable `layoutId` values.
6. **Cron schedule restrictions are enforced.** Apps that create or update
   saved searches over REST (UCC setup pages, modular input bootstrap code)
   may now get validation errors on locked-down roles
   (`limits.conf.spec:5556`, `authorize.conf.spec:459`). Prefer preset cron
   patterns (`authorize.conf.spec:485`).
7. **KV Store accelerated field size cap.** Values over 2500 bytes in an
   accelerated field are rejected on write (`limits.conf.spec:4407`).
   Checkpoint collections that accelerate a large JSON field are at risk.
8. **Manager pages moved to React.** Data inputs, Files & directories, Forwarding
   and receiving, Sourcetypes, Data models, Lookup table files, Alert actions,
   tags and others now default to React (`web-features.conf.spec:500`,
   `web-features.conf.spec:518`, `web-features.conf.spec:650`). Apps that
   deep-link to these legacy Manager pages, inject JS or CSS into them or
   screen-scrape them (including UCC docs that link to them) need retesting. The new
   `web.conf` expose entries show which REST paths Splunk Web now proxies
   (`web.conf:1172`).
9. **S2S handshake for forwarder-based TAs.** Default `audit` should be
   transparent, but a forwarder can wait up to `s2sAuthHandshakeTimeout`
   (30s) per new connection against an unresponsive indexer
   (`outputs.conf.spec:328`).
10. **`foreach` and `noop` search change flags.** Apps generating SPL with
    `foreach` over field names containing `|`, `[`, `]` or backticks, or
    using `noop preop=`, will break once admins move these flags to ENFORCE
    (`limits.conf.spec:2734`, `limits.conf.spec:2754`). Run with
    `WARN-FULL` in test to find occurrences.

Also worth knowing: the `mongod_upgrade` sourcetype is gone
(`props.conf@10.6.2.5:618`), so KV Store monitoring searches on it will go
quiet; federated searches from apps may now be filtered by discovered indexes
(`federated.conf.spec:366`).

## 6. Re-test checklist when upgrading from 10.6 or 10.8

Admins:

- [ ] Every deployment client still phones home and downloads apps from a
      10.9 deployment server; `[deployment]` or `[general]` `pass4SymmKey`
      matches (`restmap.conf:394`, `server.conf.spec:992`).
- [ ] No `authVersion = v2`, `authDomains` or `[domainPinningMap]` remains in
      any `authentication.conf` (`authentication.conf.spec@10.6.2.5:36`).
- [ ] If you set `splunkOAuthAuthorizationServer`, move it to
      `[sis:features]`; if `circularAuth = true`, decide whether you want the
      OAuth server on (`authentication.conf.spec:2369`).
- [ ] OIDC logins: role mapping per IdP, `rolesClaim`, auto-mapped roles and
      `defaultRoleIfMissing` behave as expected with the no-fallback rule
      (`authentication.conf.spec:1744`).
- [ ] SIS logins still work with your `oidcClientScopes` (needs `fedtype`)
      (`authentication.conf.spec:2461`).
- [ ] Archive inputs and indexing preview of `.gz`, `.bz2`, `.tgz` and `.zst`
      files; any custom `unarchive_cmd` has a matching
      `[allowed_unarchive_commands]` entry (`server.conf.spec:835`).
- [ ] Forwarder to indexer traffic: check splunkd.log for S2S handshake
      outcomes in `audit` before moving to `auto` or `strict`
      (`inputs.conf.spec:689`).
- [ ] Distributed search with slow or distant peers after
      `connectionTimeout` drops to 3s (`distsearch.conf.spec:160`).
- [ ] Federated search: no case-only duplicate `[provider://...]` stanzas
      (`federated.conf.spec:504`); federated index `federated.dataset` values
      pass the new validation (`indexes.conf.spec:2825`); result counts match
      10.6 with index discovery on (`federated.conf.spec:366`).
- [ ] Custom `server_dp.pem`: set `autoGeneratedSelfSigned = false` or it is
      overwritten at every start (`server.conf.spec:1524`).
- [ ] Search tier backup: `path` is an `s3://` location and
      `secondary_host_port` plus `secondary_token_name` are set if you use it
      (`server.conf.spec:7413`, `server.conf.spec:7431`).
- [ ] Workload management rules now also hit non-detached searches
      (`workload_pools.conf.spec:109`).
- [ ] Scheduled search create and edit for roles with cron restrictions
      (`limits.conf.spec:5556`).
- [ ] LDAP login under load if you set `max_concurrent_ldap_connections`
      (`limits.conf.spec:4708`).
- [ ] Dashboards or alerts on `sourcetype=mongod_upgrade`
      (`props.conf@10.6.2.5:618`).

App authors (TA, UCC, modular inputs, dashboards):

- [ ] Index creation code does not send `coldToFrozenScript` over REST
      (`indexes.conf.spec:796`).
- [ ] Python declarations (`python.required`) for every scripted input,
      modular input, custom command, REST handler and alert action; check
      against 3.13 and `latest` (`restmap.conf:1224`, `web-features.conf:458`).
- [ ] Setup pages and bootstrap code that create saved searches with custom
      cron (`authorize.conf.spec:479`).
- [ ] KV Store collections with accelerated fields: largest value under 2500
      bytes (`limits.conf.spec:4407`).
- [ ] Dashboard Studio scheduled PDF and PNG exports with tabs, including the
      ZIP delivery for multi-tab PNG (`alert_actions.conf.spec:419`).
- [ ] Links or customisations aimed at legacy Manager pages now served by
      React (`web-features.conf.spec:364`).
- [ ] Generated SPL using `foreach` or `noop preop` under `WARN-FULL`
      (`limits.conf.spec:2734`).
- [ ] Apps that read secrets back through `configs/conf-*` or `properties`:
      behaviour if an admin turns on `field_redaction`
      (`limits.conf.spec:4984`).
- [ ] Apps that use `capability::input_file` expecting it to gate
      `inputlookup` (`authorize.conf.spec:1175`).
- [ ] Apps matching removed `messages.conf` keys
      (`messages.conf@10.6.2.5:1076`).

## Open questions and limits of this review

* No 10.8 spec set exists in the repository, so 10.8 to 10.9 deltas cannot be
  separated from 10.6 to 10.8 deltas.
* Spec text only. Runtime behaviour (especially the DS authentication change,
  leftover v2 auth settings and app-level `[allowed_unarchive_commands]`) is
  unverified and should be confirmed against Splunk release notes or a test
  instance.
* `messages.conf` (+94 -40 lines) was reviewed for removed keys and new
  federated validation messages only; new informational messages are not
  listed one by one.

## Verification

`python3 data/splunk-109/check_note.py data/splunk-109/spec-review.md`
checks that every `file:LINE` citation exists, that in each table row the
setting named in the first column appears within three lines of every
citation in that row and that the six required sections are present. It
also checks that the prose has no em dashes, Oxford commas or common American spellings.
`python3 -m unittest discover -s data/splunk-109 -p 'test_*.py'` runs the
checker against this note and its own guard tests.
