# Test list

**619 test cases** across Core and Profiles S, G, T, M.

Run column: `always` = read-only; otherwise the --allow level needed (run_all.sh turns on every level); `manual` = never sent automatically.

## Core (75 tests)

| Test ID | Test name | Section | Level | Only if device has | Run |
|---|---|---|---|---|---|
| Core-001 | device (all devices): GetServices (device) | Core | Mandatory | - | always |
| Core-002 | device (all devices): GetServiceCapabilities (device) | Core | Mandatory | - | always |
| Core-003 | device (all devices): GetCapabilities (device) | Core | Mandatory | - | always |
| Core-004 | device (all devices): GetHostname (device) | Core | Mandatory | - | always |
| Core-005 | device (all devices): SetHostname (device) | Core | Mandatory | - | write |
| Core-006 | device (all devices): GetDNS (device) | Core | Mandatory | - | always |
| Core-007 | device (all devices): SetDNS (device) | Core | Mandatory | - | write |
| Core-008 | device (all devices): GetNetworkInterfaces (device) | Core | Mandatory | - | always |
| Core-009 | device (all devices): SetNetworkInterfaces (device) | Core | Mandatory | - | disruptive |
| Core-010 | device (all devices): GetNetworkProtocols (device) | Core | Mandatory | - | always |
| Core-011 | device (all devices): SetNetworkProtocols (device) | Core | Mandatory | - | disruptive |
| Core-012 | device (all devices): GetNetworkDefaultGateway (device) | Core | Mandatory | - | always |
| Core-013 | device (all devices): SetNetworkDefaultGateway (device) | Core | Mandatory | - | disruptive |
| Core-014 | device (all devices): GetDeviceInformation (device) | Core | Mandatory | - | always |
| Core-015 | device (all devices): GetSystemDateAndTime (device) | Core | Mandatory | - | always |
| Core-016 | device (all devices): SetSystemDateAndTime (device) | Core | Mandatory | - | write |
| Core-017 | device (all devices): SetSystemFactoryDefault (device) | Core | Mandatory | - | factory-reset |
| Core-018 | device (all devices): SystemReboot (device) | Core | Mandatory | - | disruptive |
| Core-019 | device (all devices): GetScopes (device) | Core | Mandatory | - | always |
| Core-020 | device (all devices): SetScopes (device) | Core | Mandatory | - | write |
| Core-021 | device (all devices): AddScopes (device) | Core | Mandatory | - | write |
| Core-022 | device (all devices): RemoveScopes (device) | Core | Mandatory | - | write |
| Core-023 | device (all devices): GetDiscoveryMode (device) | Core | Mandatory | - | always |
| Core-024 | device (all devices): SetDiscoveryMode (device) | Core | Mandatory | - | write |
| Core-025 | device (all devices): SetUser (device) | Core | Mandatory | - | write |
| Core-026 | events (all devices): CreatePullPointSubscription (events) | Core | Mandatory | - | always |
| Core-027 | events (all devices): PullMessages (events) | Core | Mandatory | - | always |
| Core-028 | events (all devices): Unsubscribe (events) | Core | Mandatory | - | always |
| Core-029 | events (all devices): GetEventProperties (events) | Core | Mandatory | - | always |
| Core-030 | device (user_config): GetUsers (device) | Core | Conditional | user_config | always |
| Core-031 | device (user_config): CreateUsers (device) | Core | Conditional | user_config | write |
| Core-032 | device (user_config): DeleteUsers (device) | Core | Conditional | user_config | write |
| Core-033 | events (renew): Renew (events) | Core | Conditional | renew | always |
| Core-034 | events (persistent_events): Seek (events) | Core | Conditional | persistent_events | always |
| Core-035 | device (hostname_dhcp): SetHostnameFromDHCP (device) | Core | Conditional | hostname_dhcp | disruptive |
| Core-036 | device (ntp): GetNTP (device) | Core | Conditional | ntp | always |
| Core-037 | device (ntp): SetNTP (device) | Core | Conditional | ntp | write |
| Core-038 | device (dynamic_dns): GetDynamicDNS (device) | Core | Conditional | dynamic_dns | always |
| Core-039 | device (dynamic_dns): SetDynamicDNS (device) | Core | Conditional | dynamic_dns | write |
| Core-040 | device (zero_config): GetZeroConfiguration (device) | Core | Conditional | zero_config | always |
| Core-041 | device (zero_config): SetZeroConfiguration (device) | Core | Conditional | zero_config | disruptive |
| Core-042 | device (ip_filter): GetIPAddressFilter (device) | Core | Conditional | ip_filter | always |
| Core-043 | device (ip_filter): SetIPAddressFilter (device) | Core | Conditional | ip_filter | disruptive |
| Core-044 | device (ip_filter): AddIPAddressFilter (device) | Core | Conditional | ip_filter | disruptive |
| Core-045 | device (ip_filter): RemoveIPAddressFilter (device) | Core | Conditional | ip_filter | disruptive |
| Core-046 | device (dot11): GetDot11Capabilities (device) | Core | Conditional | dot11 | always |
| Core-047 | device (dot11): GetDot11Status (device) | Core | Conditional | dot11 | always |
| Core-048 | device (system_backup): GetSystemBackup (device) | Core | Conditional | system_backup | always |
| Core-049 | device (geo_location): GetGeoLocation (device) | Core | Conditional | geo_location | always |
| Core-050 | device (geo_location): SetGeoLocation (device) | Core | Conditional | geo_location | write |
| Core-051 | device (geo_location): DeleteGeoLocation (device) | Core | Conditional | geo_location | write |
| Core-052 | device (snmp): GetSNMPConfiguration (device) | Core | Conditional | snmp | always |
| Core-053 | device (snmp): SetSNMPConfiguration (device) | Core | Conditional | snmp | write |
| Core-054 | device (access_policy): GetAccessPolicy (device) | Core | Conditional | access_policy | always |
| Core-055 | device (access_policy): SetAccessPolicy (device) | Core | Conditional | access_policy | write |
| Core-056 | device (remote_user): GetRemoteUser (device) | Core | Conditional | remote_user | always |
| Core-057 | device (remote_user): SetRemoteUser (device) | Core | Conditional | remote_user | write |
| Core-058 | device (password_complexity): GetPasswordComplexityOptions (device) | Core | Conditional | password_complexity | always |
| Core-059 | device (password_complexity): GetPasswordComplexityConfiguration (device) | Core | Conditional | password_complexity | always |
| Core-060 | device (password_complexity): SetPasswordComplexityConfiguration (device) | Core | Conditional | password_complexity | write |
| Core-061 | device (password_history): GetPasswordHistoryConfiguration (device) | Core | Conditional | password_history | always |
| Core-062 | device (password_history): SetPasswordHistoryConfiguration (device) | Core | Conditional | password_history | write |
| Core-063 | device (auth_failure_warnings): GetAuthFailureWarningOptions (device) | Core | Conditional | auth_failure_warnings | always |
| Core-064 | device (auth_failure_warnings): GetAuthFailureWarningConfiguration (device) | Core | Conditional | auth_failure_warnings | always |
| Core-065 | device (auth_failure_warnings): SetAuthFailureWarningConfiguration (device) | Core | Conditional | auth_failure_warnings | write |
| Core-066 | device (storage_config): GetStorageConfigurations (device) | Core | Conditional | storage_config | always |
| Core-067 | device (storage_config): CreateStorageConfiguration (device) | Core | Conditional | storage_config | write |
| Core-068 | device (storage_config): GetStorageConfiguration (device) | Core | Conditional | storage_config | always |
| Core-069 | device (storage_config): SetStorageConfiguration (device) | Core | Conditional | storage_config | write |
| Core-070 | device (storage_config): DeleteStorageConfiguration (device) | Core | Conditional | storage_config | write |
| Core-071 | device (all devices): GetSystemLog (device) | Core | Optional | - | always |
| Core-072 | device (all devices): GetSystemSupportInformation (device) | Core | Optional | - | always |
| Core-073 | device (all devices): GetSystemUris (device) | Core | Optional | - | always |
| Core-074 | device (all devices): GetEndpointReference (device) | Core | Optional | - | always |
| Core-075 | device (all devices): GetWsdlUrl (device) | Core | Optional | - | always |

## Profile S (128 tests)

| Test ID | Test name | Section | Level | Only if device has | Run |
|---|---|---|---|---|---|
| S-001 | User authentication: wsse (auth) | 7.1 | Mandatory | - | always |
| S-002 | User authentication: digest (auth) | 7.1 | Optional | - | always |
| S-003 | Capabilities: GetCapabilities (device) | 7.2 | Mandatory | - | always |
| S-004 | Capabilities: GetWsdlUrl (device) | 7.2 | Mandatory | - | always |
| S-005 | Discovery: probe (discovery) | 7.3 | Mandatory | - | always |
| S-006 | Discovery: GetDiscoveryMode (device) | 7.3 | Mandatory | - | always |
| S-007 | Discovery: SetDiscoveryMode (device) | 7.3 | Mandatory | - | write |
| S-008 | Discovery: GetScopes (device) | 7.3 | Mandatory | - | always |
| S-009 | Discovery: SetScopes (device) | 7.3 | Mandatory | - | write |
| S-010 | Discovery: AddScopes (device) | 7.3 | Mandatory | - | write |
| S-011 | Discovery: RemoveScopes (device) | 7.3 | Mandatory | - | write |
| S-012 | Network configuration: GetHostname (device) | 7.4 | Mandatory | - | always |
| S-013 | Network configuration: SetHostname (device) | 7.4 | Mandatory | - | write |
| S-014 | Network configuration: GetDNS (device) | 7.4 | Mandatory | - | always |
| S-015 | Network configuration: SetDNS (device) | 7.4 | Mandatory | - | write |
| S-016 | Network configuration: GetNetworkInterfaces (device) | 7.4 | Mandatory | - | always |
| S-017 | Network configuration: SetNetworkInterfaces (device) | 7.4 | Mandatory | - | disruptive |
| S-018 | Network configuration: GetNetworkProtocols (device) | 7.4 | Mandatory | - | always |
| S-019 | Network configuration: SetNetworkProtocols (device) | 7.4 | Mandatory | - | disruptive |
| S-020 | Network configuration: GetNetworkDefaultGateway (device) | 7.4 | Mandatory | - | always |
| S-021 | Network configuration: SetNetworkDefaultGateway (device) | 7.4 | Mandatory | - | disruptive |
| S-022 | System: GetDeviceInformation (device) | 7.5 | Mandatory | - | always |
| S-023 | System: GetSystemDateAndTime (device) | 7.5 | Mandatory | - | always |
| S-024 | System: SetSystemDateAndTime (device) | 7.5 | Mandatory | - | write |
| S-025 | System: SetSystemFactoryDefault (device) | 7.5 | Mandatory | - | factory-reset |
| S-026 | System: SystemReboot (device) | 7.5 | Mandatory | - | disruptive |
| S-027 | User handling: GetUsers (device) | 7.6 | Mandatory | - | always |
| S-028 | User handling: CreateUsers (device) | 7.6 | Mandatory | - | write |
| S-029 | User handling: DeleteUsers (device) | 7.6 | Mandatory | - | write |
| S-030 | User handling: SetUser (device) | 7.6 | Mandatory | - | write |
| S-031 | Event handling: SetSynchronizationPoint (events) | 7.7 | Mandatory | - | always |
| S-032 | Event handling: CreatePullPointSubscription (events) | 7.7 | Mandatory | - | always |
| S-033 | Event handling: PullMessages (events) | 7.7 | Mandatory | - | always |
| S-034 | Event handling: GetEventProperties (events) | 7.7 | Mandatory | - | always |
| S-035 | Event handling: Unsubscribe (events) | 7.7 | Mandatory | - | always |
| S-036 | Event handling: TopicFilter (events) | 7.7 | Mandatory | - | always |
| S-037 | Event handling: MessageContentFilter (events) | 7.7 | Mandatory | - | always |
| S-038 | Event handling: Notify (events) | 7.7 | Mandatory | - | always |
| S-039 | Event handling: Subscribe (events) | 7.7 | Mandatory | - | always |
| S-040 | Event handling: Renew (events) | 7.7 | Mandatory | - | always |
| S-041 | Video streaming: GetProfiles (media) | 7.8 | Mandatory | - | always |
| S-042 | Video streaming: GetStreamUri (media) | 7.8 | Mandatory | - | always |
| S-043 | Video streaming: rtsp (stream) | 7.8 | Mandatory | - | always |
| S-044 | Video streaming MJPEG: mjpeg (stream) | 7.9 | Mandatory | - | always |
| S-045 | Video streaming MJPEG: jpeg_extension (stream) | 7.9 | Conditional | jpeg_extension | always |
| S-046 | Video encoder configuration: GetVideoEncoderConfigurations (media) | 7.10 | Mandatory | - | always |
| S-047 | Video encoder configuration: GetVideoEncoderConfiguration (media) | 7.10 | Mandatory | - | always |
| S-048 | Video encoder configuration: GetCompatibleVideoEncoderConfigurations (media) | 7.10 | Mandatory | - | always |
| S-049 | Video encoder configuration: GetVideoEncoderConfigurationOptions (media) | 7.10 | Mandatory | - | always |
| S-050 | Video encoder configuration: SetVideoEncoderConfiguration (media) | 7.10 | Mandatory | - | write |
| S-051 | Video encoder configuration: AddVideoEncoderConfiguration (media) | 7.10 | Mandatory | - | write |
| S-052 | Video encoder configuration: RemoveVideoEncoderConfiguration (media) | 7.10 | Mandatory | - | write |
| S-053 | Video encoder configuration: GetGuaranteedNumberOfVideoEncoderInstances (media) | 7.10 | Mandatory | - | always |
| S-054 | Media profile configuration: GetProfiles (media) | 7.11 | Mandatory | - | always |
| S-055 | Media profile configuration: GetProfile (media) | 7.11 | Mandatory | - | always |
| S-056 | Media profile configuration: CreateProfile (media) | 7.11 | Mandatory | - | write |
| S-057 | Media profile configuration: DeleteProfile (media) | 7.11 | Mandatory | - | write |
| S-058 | Video source configuration: GetVideoSources (media) | 7.12 | Mandatory | - | always |
| S-059 | Video source configuration: GetVideoSourceConfigurations (media) | 7.12 | Mandatory | - | always |
| S-060 | Video source configuration: GetVideoSourceConfiguration (media) | 7.12 | Mandatory | - | always |
| S-061 | Video source configuration: GetCompatibleVideoSourceConfigurations (media) | 7.12 | Mandatory | - | always |
| S-062 | Video source configuration: GetVideoSourceConfigurationOptions (media) | 7.12 | Mandatory | - | always |
| S-063 | Video source configuration: SetVideoSourceConfiguration (media) | 7.12 | Mandatory | - | write |
| S-064 | Video source configuration: AddVideoSourceConfiguration (media) | 7.12 | Mandatory | - | write |
| S-065 | Video source configuration: RemoveVideoSourceConfiguration (media) | 7.12 | Mandatory | - | write |
| S-066 | Metadata configuration: GetMetadataConfigurations (media) | 7.13 | Mandatory | - | always |
| S-067 | Metadata configuration: GetMetadataConfiguration (media) | 7.13 | Mandatory | - | always |
| S-068 | Metadata configuration: GetCompatibleMetadataConfigurations (media) | 7.13 | Mandatory | - | always |
| S-069 | Metadata configuration: GetMetadataConfigurationOptions (media) | 7.13 | Mandatory | - | always |
| S-070 | Metadata configuration: SetMetadataConfiguration (media) | 7.13 | Mandatory | - | write |
| S-071 | Metadata configuration: AddMetadataConfiguration (media) | 7.13 | Mandatory | - | write |
| S-072 | Metadata configuration: RemoveMetadataConfiguration (media) | 7.13 | Mandatory | - | write |
| S-073 | MPEG4 streaming: mpeg4 (stream) | 8.1 | Conditional | mpeg4 | always |
| S-074 | MPEG4 streaming: SetSynchronizationPoint (media) | 8.1 | Conditional | mpeg4 | write |
| S-075 | H.264 streaming: h264 (stream) | 8.2 | Conditional | h264 | always |
| S-076 | H.264 streaming: SetSynchronizationPoint (media) | 8.2 | Conditional | h264 | write |
| S-077 | PTZ: AddPTZConfiguration (media) | 8.3 | Conditional | ptz | write |
| S-078 | PTZ: RemovePTZConfiguration (media) | 8.3 | Conditional | ptz | write |
| S-079 | PTZ: GetNodes (ptz) | 8.3 | Conditional | ptz | always |
| S-080 | PTZ: GetNode (ptz) | 8.3 | Conditional | ptz | always |
| S-081 | PTZ: GetConfigurations (ptz) | 8.3 | Conditional | ptz | always |
| S-082 | PTZ: GetConfiguration (ptz) | 8.3 | Conditional | ptz | always |
| S-083 | PTZ: GetConfigurationOptions (ptz) | 8.3 | Conditional | ptz | always |
| S-084 | PTZ: SetConfiguration (ptz) | 8.3 | Conditional | ptz | write |
| S-085 | PTZ: ContinuousMove (ptz) | 8.3 | Conditional | ptz | move |
| S-086 | PTZ: Stop (ptz) | 8.3 | Conditional | ptz | move |
| S-087 | PTZ: GetStatus (ptz) | 8.3 | Conditional | ptz | always |
| S-088 | PTZ absolute positioning: AbsoluteMove (ptz) | 8.4 | Conditional | ptz_absolute | move |
| S-089 | PTZ relative positioning: RelativeMove (ptz) | 8.5 | Conditional | ptz_relative | move |
| S-090 | PTZ presets: SetPreset (ptz) | 8.6 | Conditional | ptz_presets | move |
| S-091 | PTZ presets: GetPresets (ptz) | 8.6 | Conditional | ptz_presets | always |
| S-092 | PTZ presets: GotoPreset (ptz) | 8.6 | Conditional | ptz_presets | move |
| S-093 | PTZ presets: RemovePreset (ptz) | 8.6 | Conditional | ptz_presets | move |
| S-094 | PTZ home position: GotoHomePosition (ptz) | 8.7 | Conditional | ptz_home | move |
| S-095 | PTZ home position: SetHomePosition (ptz) | 8.7 | Conditional | ptz_home, ptz_configurable_home | disruptive |
| S-096 | PTZ auxiliary command: SendAuxiliaryCommand (ptz) | 8.8 | Conditional | ptz_aux | disruptive |
| S-097 | Audio streaming: GetAudioSources (media) | 8.9 | Conditional | audio | always |
| S-098 | Audio streaming: GetAudioSourceConfigurations (media) | 8.9 | Conditional | audio | always |
| S-099 | Audio streaming: GetAudioSourceConfiguration (media) | 8.9 | Conditional | audio | always |
| S-100 | Audio streaming: GetCompatibleAudioSourceConfigurations (media) | 8.9 | Conditional | audio | always |
| S-101 | Audio streaming: GetAudioSourceConfigurationOptions (media) | 8.9 | Conditional | audio | always |
| S-102 | Audio streaming: SetAudioSourceConfiguration (media) | 8.9 | Conditional | audio | write |
| S-103 | Audio streaming: AddAudioSourceConfiguration (media) | 8.9 | Conditional | audio | write |
| S-104 | Audio streaming: RemoveAudioSourceConfiguration (media) | 8.9 | Conditional | audio | write |
| S-105 | Audio streaming: GetAudioEncoderConfigurations (media) | 8.9 | Conditional | audio | always |
| S-106 | Audio streaming: GetAudioEncoderConfiguration (media) | 8.9 | Conditional | audio | always |
| S-107 | Audio streaming: GetCompatibleAudioEncoderConfigurations (media) | 8.9 | Conditional | audio | always |
| S-108 | Audio streaming: GetAudioEncoderConfigurationOptions (media) | 8.9 | Conditional | audio | always |
| S-109 | Audio streaming: SetAudioEncoderConfiguration (media) | 8.9 | Conditional | audio | write |
| S-110 | Audio streaming: AddAudioEncoderConfiguration (media) | 8.9 | Conditional | audio | write |
| S-111 | Audio streaming: RemoveAudioEncoderConfiguration (media) | 8.9 | Conditional | audio | write |
| S-112 | Audio G.726: g726 (stream) | 8.10 | Conditional | g726 | always |
| S-113 | Audio AAC: aac (stream) | 8.11 | Conditional | aac | always |
| S-114 | Multicast streaming: StartMulticastStreaming (media) | 8.12 | Conditional | multicast | write |
| S-115 | Multicast streaming: StopMulticastStreaming (media) | 8.12 | Conditional | multicast | write |
| S-116 | Relay outputs: GetRelayOutputs (device) | 8.13 | Conditional | relay | always |
| S-117 | Relay outputs: SetRelayOutputSettings (device) | 8.13 | Conditional | relay | disruptive |
| S-118 | Relay outputs: SetRelayOutputState (device) | 8.13 | Conditional | relay | disruptive |
| S-119 | NTP: GetNTP (device) | 8.14 | Conditional | ntp | always |
| S-120 | NTP: SetNTP (device) | 8.14 | Conditional | ntp | write |
| S-121 | Dynamic DNS: GetDynamicDNS (device) | 8.15 | Conditional | dynamic_dns | always |
| S-122 | Dynamic DNS: SetDynamicDNS (device) | 8.15 | Conditional | dynamic_dns | write |
| S-123 | Zero configuration: GetZeroConfiguration (device) | 8.16 | Conditional | zero_config | always |
| S-124 | Zero configuration: SetZeroConfiguration (device) | 8.16 | Conditional | zero_config | disruptive |
| S-125 | IP address filtering: GetIPAddressFilter (device) | 8.17 | Conditional | ip_filter | always |
| S-126 | IP address filtering: SetIPAddressFilter (device) | 8.17 | Conditional | ip_filter | disruptive |
| S-127 | IP address filtering: AddIPAddressFilter (device) | 8.17 | Conditional | ip_filter | disruptive |
| S-128 | IP address filtering: RemoveIPAddressFilter (device) | 8.17 | Conditional | ip_filter | disruptive |

## Profile G (127 tests)

| Test ID | Test name | Section | Level | Only if device has | Run |
|---|---|---|---|---|---|
| G-001 | Security: digest (auth) | 7.1 | Mandatory | - | always |
| G-002 | Capabilities: GetServices (device) | 7.2 | Mandatory | - | always |
| G-003 | Capabilities: GetServiceCapabilities (device) | 7.2 | Mandatory | - | always |
| G-004 | Capabilities: GetWsdlUrl (device) | 7.2 | Mandatory | - | always |
| G-005 | Capabilities: GetServiceCapabilities (recording) | 7.2 | Mandatory | - | always |
| G-006 | Capabilities: GetServiceCapabilities (replay) | 7.2 | Mandatory | - | always |
| G-007 | Capabilities: GetServiceCapabilities (search) | 7.2 | Mandatory | - | always |
| G-008 | Capabilities: GetServiceCapabilities (events) | 7.2 | Mandatory | - | always |
| G-009 | Capabilities: GetServiceCapabilities (receiver) | 7.2 | Conditional | receiver | always |
| G-010 | Capabilities: GetServiceCapabilities (media) | 7.2 | Conditional | onboard_source | always |
| G-011 | Recording search: GetRecordingSummary (search) | 7.3 | Mandatory | - | always |
| G-012 | Recording search: GetRecordingInformation (search) | 7.3 | Mandatory | - | always |
| G-013 | Recording search: GetMediaAttributes (search) | 7.3 | Mandatory | - | always |
| G-014 | Recording search: FindRecordings (search) | 7.3 | Mandatory | - | always |
| G-015 | Recording search: GetRecordingSearchResults (search) | 7.3 | Mandatory | - | always |
| G-016 | Recording search: FindEvents (search) | 7.3 | Mandatory | - | always |
| G-017 | Recording search: GetEventSearchResults (search) | 7.3 | Mandatory | - | always |
| G-018 | Recording search: EndSearch (search) | 7.3 | Mandatory | - | always |
| G-019 | Recording search: RecordingHistory/Recording/State (topic) | 7.3 | Mandatory | - | always |
| G-020 | Recording search: RecordingHistory/Track/State (topic) | 7.3 | Mandatory | - | always |
| G-021 | Recording search: XPathDialect (search) | 7.3 | Mandatory | - | always |
| G-022 | Replay control: GetReplayUri (replay) | 7.4 | Mandatory | - | always |
| G-023 | Replay control: GetReplayConfiguration (replay) | 7.4 | Mandatory | - | always |
| G-024 | Replay control: SetReplayConfiguration (replay) | 7.4 | Mandatory | - | write |
| G-025 | Replay control: replay (stream) | 7.4 | Mandatory | - | always |
| G-026 | Dynamic recordings: CreateRecording (recording) | 8.1 | Conditional | dynamic_recordings | write |
| G-027 | Dynamic recordings: DeleteRecording (recording) | 8.1 | Conditional | dynamic_recordings | write |
| G-028 | Dynamic tracks: CreateTrack (recording) | 8.1.4 | Conditional | dynamic_tracks | write |
| G-029 | Dynamic tracks: DeleteTrack (recording) | 8.1.4 | Conditional | dynamic_tracks | write |
| G-030 | Recording control: GetRecordings (recording) | 9.1 | Mandatory | - | always |
| G-031 | Recording control: CreateRecordingJob (recording) | 9.1 | Mandatory | - | write |
| G-032 | Recording control: DeleteRecordingJob (recording) | 9.1 | Mandatory | - | write |
| G-033 | Recording control: GetRecordingJobs (recording) | 9.1 | Mandatory | - | always |
| G-034 | Recording control: GetRecordingJobState (recording) | 9.1 | Mandatory | - | always |
| G-035 | Recording control: SetRecordingJobMode (recording) | 9.1 | Mandatory | - | write |
| G-036 | Recording control: GetRecordingOptions (recording) | 9.1 | Mandatory | - | always |
| G-037 | Recording control: RecordingConfig/JobState (topic) | 9.1 | Mandatory | - | always |
| G-038 | On-board media source: GetProfiles (media) | 9.1.4 | Conditional | onboard_source | always |
| G-039 | On-board media source: GetProfile (media) | 9.1.4 | Conditional | onboard_source | always |
| G-040 | On-board media source: CreateProfile (media) | 9.1.4 | Conditional | onboard_source | write |
| G-041 | On-board media source: DeleteProfile (media) | 9.1.4 | Conditional | onboard_source | write |
| G-042 | On-board media source: GetVideoSources (media) | 9.1.4 | Conditional | onboard_source | always |
| G-043 | On-board media source: GetVideoSourceConfigurations (media) | 9.1.4 | Conditional | onboard_source | always |
| G-044 | On-board media source: GetVideoSourceConfiguration (media) | 9.1.4 | Conditional | onboard_source | always |
| G-045 | On-board media source: GetCompatibleVideoSourceConfigurations (media) | 9.1.4 | Conditional | onboard_source | always |
| G-046 | On-board media source: GetVideoSourceConfigurationOptions (media) | 9.1.4 | Conditional | onboard_source | always |
| G-047 | On-board media source: SetVideoSourceConfiguration (media) | 9.1.4 | Conditional | onboard_source | write |
| G-048 | On-board media source: AddVideoSourceConfiguration (media) | 9.1.4 | Conditional | onboard_source | write |
| G-049 | On-board media source: RemoveVideoSourceConfiguration (media) | 9.1.4 | Conditional | onboard_source | write |
| G-050 | On-board media source: GetVideoEncoderConfigurations (media) | 9.1.4 | Conditional | onboard_source | always |
| G-051 | On-board media source: GetVideoEncoderConfiguration (media) | 9.1.4 | Conditional | onboard_source | always |
| G-052 | On-board media source: GetCompatibleVideoEncoderConfigurations (media) | 9.1.4 | Conditional | onboard_source | always |
| G-053 | On-board media source: GetVideoEncoderConfigurationOptions (media) | 9.1.4 | Conditional | onboard_source | always |
| G-054 | On-board media source: SetVideoEncoderConfiguration (media) | 9.1.4 | Conditional | onboard_source | write |
| G-055 | On-board media source: AddVideoEncoderConfiguration (media) | 9.1.4 | Conditional | onboard_source | write |
| G-056 | On-board media source: RemoveVideoEncoderConfiguration (media) | 9.1.4 | Conditional | onboard_source | write |
| G-057 | On-board media source: GetGuaranteedNumberOfVideoEncoderInstances (media) | 9.1.4 | Conditional | onboard_source | always |
| G-058 | On-board media source: GetMetadataConfigurations (media) | 9.1.4 | Conditional | onboard_source | always |
| G-059 | On-board media source: GetMetadataConfiguration (media) | 9.1.4 | Conditional | onboard_source | always |
| G-060 | On-board media source: GetCompatibleMetadataConfigurations (media) | 9.1.4 | Conditional | onboard_source | always |
| G-061 | On-board media source: GetMetadataConfigurationOptions (media) | 9.1.4 | Conditional | onboard_source | always |
| G-062 | On-board media source: SetMetadataConfiguration (media) | 9.1.4 | Conditional | onboard_source | write |
| G-063 | On-board media source: AddMetadataConfiguration (media) | 9.1.4 | Conditional | onboard_source | write |
| G-064 | On-board media source: RemoveMetadataConfiguration (media) | 9.1.4 | Conditional | onboard_source | write |
| G-065 | On-board audio source: GetAudioSources (media) | 9.1.4a | Conditional | onboard_audio | always |
| G-066 | On-board audio source: GetAudioSourceConfigurations (media) | 9.1.4a | Conditional | onboard_audio | always |
| G-067 | On-board audio source: GetAudioSourceConfiguration (media) | 9.1.4a | Conditional | onboard_audio | always |
| G-068 | On-board audio source: GetCompatibleAudioSourceConfigurations (media) | 9.1.4a | Conditional | onboard_audio | always |
| G-069 | On-board audio source: GetAudioSourceConfigurationOptions (media) | 9.1.4a | Conditional | onboard_audio | always |
| G-070 | On-board audio source: SetAudioSourceConfiguration (media) | 9.1.4a | Conditional | onboard_audio | write |
| G-071 | On-board audio source: AddAudioSourceConfiguration (media) | 9.1.4a | Conditional | onboard_audio | write |
| G-072 | On-board audio source: RemoveAudioSourceConfiguration (media) | 9.1.4a | Conditional | onboard_audio | write |
| G-073 | On-board audio source: GetAudioEncoderConfigurations (media) | 9.1.4a | Conditional | onboard_audio | always |
| G-074 | On-board audio source: GetAudioEncoderConfiguration (media) | 9.1.4a | Conditional | onboard_audio | always |
| G-075 | On-board audio source: GetCompatibleAudioEncoderConfigurations (media) | 9.1.4a | Conditional | onboard_audio | always |
| G-076 | On-board audio source: GetAudioEncoderConfigurationOptions (media) | 9.1.4a | Conditional | onboard_audio | always |
| G-077 | On-board audio source: SetAudioEncoderConfiguration (media) | 9.1.4a | Conditional | onboard_audio | write |
| G-078 | On-board audio source: AddAudioEncoderConfiguration (media) | 9.1.4a | Conditional | onboard_audio | write |
| G-079 | On-board audio source: RemoveAudioEncoderConfiguration (media) | 9.1.4a | Conditional | onboard_audio | write |
| G-080 | Receiver as source: GetReceivers (receiver) | 9.1.5 | Conditional | receiver | always |
| G-081 | Receiver as source: GetReceiver (receiver) | 9.1.5 | Conditional | receiver | always |
| G-082 | Receiver as source: CreateReceiver (receiver) | 9.1.5 | Conditional | receiver | write |
| G-083 | Receiver as source: DeleteReceiver (receiver) | 9.1.5 | Conditional | receiver | write |
| G-084 | Receiver as source: ConfigureReceiver (receiver) | 9.1.5 | Conditional | receiver | write |
| G-085 | Receiver as source: SetReceiverMode (receiver) | 9.1.5 | Conditional | receiver | write |
| G-086 | Receiver as source: GetReceiverState (receiver) | 9.1.5 | Conditional | receiver | always |
| G-087 | Recording and job configuration: GetRecordingConfiguration (recording) | 9.2 | Mandatory | - | always |
| G-088 | Recording and job configuration: SetRecordingConfiguration (recording) | 9.2 | Mandatory | - | write |
| G-089 | Recording and job configuration: GetTrackConfiguration (recording) | 9.2 | Mandatory | - | always |
| G-090 | Recording and job configuration: SetTrackConfiguration (recording) | 9.2 | Mandatory | - | write |
| G-091 | Recording and job configuration: GetRecordingJobConfiguration (recording) | 9.2 | Mandatory | - | always |
| G-092 | Recording and job configuration: SetRecordingJobConfiguration (recording) | 9.2 | Mandatory | - | write |
| G-093 | Discovery: probe (discovery) | 9.3 | Mandatory | - | always |
| G-094 | Discovery: GetDiscoveryMode (device) | 9.3 | Mandatory | - | always |
| G-095 | Discovery: SetDiscoveryMode (device) | 9.3 | Mandatory | - | write |
| G-096 | Discovery: GetScopes (device) | 9.3 | Mandatory | - | always |
| G-097 | Discovery: SetScopes (device) | 9.3 | Mandatory | - | write |
| G-098 | Discovery: AddScopes (device) | 9.3 | Mandatory | - | write |
| G-099 | Discovery: RemoveScopes (device) | 9.3 | Mandatory | - | write |
| G-100 | Discovery: G (scope) | 9.3 | Mandatory | - | always |
| G-101 | Network configuration: GetHostname (device) | 9.4 | Mandatory | - | always |
| G-102 | Network configuration: SetHostname (device) | 9.4 | Mandatory | - | write |
| G-103 | Network configuration: GetDNS (device) | 9.4 | Mandatory | - | always |
| G-104 | Network configuration: SetDNS (device) | 9.4 | Mandatory | - | write |
| G-105 | Network configuration: GetNetworkInterfaces (device) | 9.4 | Mandatory | - | always |
| G-106 | Network configuration: SetNetworkInterfaces (device) | 9.4 | Mandatory | - | disruptive |
| G-107 | Network configuration: GetNetworkProtocols (device) | 9.4 | Mandatory | - | always |
| G-108 | Network configuration: SetNetworkProtocols (device) | 9.4 | Mandatory | - | disruptive |
| G-109 | Network configuration: GetNetworkDefaultGateway (device) | 9.4 | Mandatory | - | always |
| G-110 | Network configuration: SetNetworkDefaultGateway (device) | 9.4 | Mandatory | - | disruptive |
| G-111 | System: GetDeviceInformation (device) | 9.5 | Mandatory | - | always |
| G-112 | System: GetSystemDateAndTime (device) | 9.5 | Mandatory | - | always |
| G-113 | System: SetSystemDateAndTime (device) | 9.5 | Mandatory | - | write |
| G-114 | System: SetSystemFactoryDefault (device) | 9.5 | Mandatory | - | factory-reset |
| G-115 | System: SystemReboot (device) | 9.5 | Mandatory | - | disruptive |
| G-116 | User handling: GetUsers (device) | 9.6 | Mandatory | - | always |
| G-117 | User handling: CreateUsers (device) | 9.6 | Mandatory | - | write |
| G-118 | User handling: DeleteUsers (device) | 9.6 | Mandatory | - | write |
| G-119 | User handling: SetUser (device) | 9.6 | Mandatory | - | write |
| G-120 | Event handling: SetSynchronizationPoint (events) | 9.7 | Mandatory | - | always |
| G-121 | Event handling: CreatePullPointSubscription (events) | 9.7 | Mandatory | - | always |
| G-122 | Event handling: PullMessages (events) | 9.7 | Mandatory | - | always |
| G-123 | Event handling: GetEventProperties (events) | 9.7 | Mandatory | - | always |
| G-124 | Event handling: Unsubscribe (events) | 9.7 | Mandatory | - | always |
| G-125 | Event handling: TopicFilter (events) | 9.7 | Mandatory | - | always |
| G-126 | Event handling: MessageContentFilter (events) | 9.7 | Mandatory | - | always |
| G-127 | Event handling: Renew (events) | 9.7 | Mandatory | - | always |

## Profile T (196 tests)

| Test ID | Test name | Section | Level | Only if device has | Run |
|---|---|---|---|---|---|
| T-001 | User authentication: digest (auth) | 7.1 | Mandatory | - | always |
| T-002 | Capabilities: GetServices (device) | 7.2 | Mandatory | - | always |
| T-003 | Capabilities: GetServiceCapabilities (device) | 7.2 | Mandatory | - | always |
| T-004 | Capabilities: GetWsdlUrl (device) | 7.2 | Mandatory | - | always |
| T-005 | Capabilities: GetServiceCapabilities (events) | 7.2 | Mandatory | - | always |
| T-006 | Capabilities: GetServiceCapabilities (media2) | 7.2 | Mandatory | - | always |
| T-007 | Capabilities: GetServiceCapabilities (imaging) | 7.2 | Mandatory | - | always |
| T-008 | Capabilities: GetServiceCapabilities (ptz) | 7.2 | Conditional | ptz | always |
| T-009 | Capabilities: GetServiceCapabilities (deviceio) | 7.2 | Mandatory | - | always |
| T-010 | Capabilities: GetServiceCapabilities (analytics) | 7.2 | Conditional | analytics | always |
| T-011 | Discovery: probe (discovery) | 7.3 | Mandatory | - | always |
| T-012 | Discovery: GetDiscoveryMode (device) | 7.3 | Mandatory | - | always |
| T-013 | Discovery: SetDiscoveryMode (device) | 7.3 | Mandatory | - | write |
| T-014 | Discovery: GetScopes (device) | 7.3 | Mandatory | - | always |
| T-015 | Discovery: SetScopes (device) | 7.3 | Mandatory | - | write |
| T-016 | Discovery: AddScopes (device) | 7.3 | Mandatory | - | write |
| T-017 | Discovery: RemoveScopes (device) | 7.3 | Mandatory | - | write |
| T-018 | Discovery: T (scope) | 7.3 | Mandatory | - | always |
| T-019 | Network configuration: GetHostname (device) | 7.4 | Mandatory | - | always |
| T-020 | Network configuration: SetHostname (device) | 7.4 | Mandatory | - | write |
| T-021 | Network configuration: GetDNS (device) | 7.4 | Mandatory | - | always |
| T-022 | Network configuration: SetDNS (device) | 7.4 | Mandatory | - | write |
| T-023 | Network configuration: GetNetworkInterfaces (device) | 7.4 | Mandatory | - | always |
| T-024 | Network configuration: SetNetworkInterfaces (device) | 7.4 | Mandatory | - | disruptive |
| T-025 | Network configuration: GetNetworkProtocols (device) | 7.4 | Mandatory | - | always |
| T-026 | Network configuration: SetNetworkProtocols (device) | 7.4 | Mandatory | - | disruptive |
| T-027 | Network configuration: GetNetworkDefaultGateway (device) | 7.4 | Mandatory | - | always |
| T-028 | Network configuration: SetNetworkDefaultGateway (device) | 7.4 | Mandatory | - | disruptive |
| T-029 | System: GetDeviceInformation (device) | 7.5 | Mandatory | - | always |
| T-030 | System: GetSystemDateAndTime (device) | 7.5 | Mandatory | - | always |
| T-031 | System: SetSystemDateAndTime (device) | 7.5 | Mandatory | - | write |
| T-032 | System: SetSystemFactoryDefault (device) | 7.5 | Mandatory | - | factory-reset |
| T-033 | System: SystemReboot (device) | 7.5 | Mandatory | - | disruptive |
| T-034 | User handling: GetUsers (device) | 7.6 | Mandatory | - | always |
| T-035 | User handling: CreateUsers (device) | 7.6 | Mandatory | - | write |
| T-036 | User handling: DeleteUsers (device) | 7.6 | Mandatory | - | write |
| T-037 | User handling: SetUser (device) | 7.6 | Mandatory | - | write |
| T-038 | Event handling: SetSynchronizationPoint (events) | 7.7 | Mandatory | - | always |
| T-039 | Event handling: CreatePullPointSubscription (events) | 7.7 | Mandatory | - | always |
| T-040 | Event handling: PullMessages (events) | 7.7 | Mandatory | - | always |
| T-041 | Event handling: GetEventProperties (events) | 7.7 | Mandatory | - | always |
| T-042 | Event handling: Unsubscribe (events) | 7.7 | Mandatory | - | always |
| T-043 | Event handling: TopicFilter (events) | 7.7 | Mandatory | - | always |
| T-044 | Event handling: MessageContentFilter (events) | 7.7 | Mandatory | - | always |
| T-045 | Media profile management: CreateProfile (media2) | 7.8 | Mandatory | - | write |
| T-046 | Media profile management: DeleteProfile (media2) | 7.8 | Mandatory | - | write |
| T-047 | Media profile management: GetVideoSourceConfigurations (media2) | 7.8 | Mandatory | - | always |
| T-048 | Media profile management: GetVideoEncoderInstances (media2) | 7.8 | Mandatory | - | always |
| T-049 | Media profile management: Media/ProfileChanged (topic) | 7.8 | Mandatory | - | always |
| T-050 | Video streaming: GetProfiles (media2) | 7.9 | Mandatory | - | always |
| T-051 | Video streaming: GetStreamUri (media2) | 7.9 | Mandatory | - | always |
| T-052 | Video streaming: h264 (stream) | 7.9 | Mandatory (one of video_codec) | - | always |
| T-053 | Video streaming: h265 (stream) | 7.9 | Mandatory (one of video_codec) | - | always |
| T-054 | Video streaming: udp (video) | 7.9 | Mandatory | - | always |
| T-055 | Video streaming: tcp (video) | 7.9 | Mandatory | - | always |
| T-056 | Video streaming: http (video) | 7.9 | Mandatory | - | always |
| T-057 | Video streaming: https (video) | 7.9 | Conditional | https | always |
| T-058 | Video streaming: websocket (video) | 7.9 | Conditional | websocket | always |
| T-059 | Video streaming: multicast (video) | 7.9 | Mandatory | - | always |
| T-060 | Video streaming: SetSynchronizationPoint (media2) | 7.9 | Mandatory | - | write |
| T-061 | Video streaming: rtsps (video) | 7.9 | Optional | - | always |
| T-062 | Video profile configuration: GetProfiles (media2) | 7.10 | Mandatory | - | always |
| T-063 | Video profile configuration: GetVideoSourceConfigurations (media2) | 7.10 | Mandatory | - | always |
| T-064 | Video profile configuration: GetVideoEncoderConfigurations (media2) | 7.10 | Mandatory | - | always |
| T-065 | Video profile configuration: AddConfiguration (media2) | 7.10 | Mandatory | - | write |
| T-066 | Video profile configuration: RemoveConfiguration (media2) | 7.10 | Mandatory | - | write |
| T-067 | Video profile configuration: GetVideoSources (deviceio) | 7.10 | Mandatory | - | always |
| T-068 | Video source configuration: GetVideoSourceConfigurations (media2) | 7.11 | Mandatory | - | always |
| T-069 | Video source configuration: GetVideoSourceConfigurationOptions (media2) | 7.11 | Mandatory | - | always |
| T-070 | Video source configuration: SetVideoSourceConfiguration (media2) | 7.11 | Mandatory | - | write |
| T-071 | Video source configuration: Media/ConfigurationChanged (topic) | 7.11 | Mandatory | - | always |
| T-072 | Video encoder configuration: GetVideoEncoderConfigurations (media2) | 7.12 | Mandatory | - | always |
| T-073 | Video encoder configuration: GetVideoEncoderConfigurationOptions (media2) | 7.12 | Mandatory | - | always |
| T-074 | Video encoder configuration: SetVideoEncoderConfiguration (media2) | 7.12 | Mandatory | - | write |
| T-075 | Metadata streaming: GetProfiles (media2) | 7.13 | Mandatory | - | always |
| T-076 | Metadata streaming: GetStreamUri (media2) | 7.13 | Mandatory | - | always |
| T-077 | Metadata streaming: rtsp (metadata) | 7.13 | Mandatory | - | always |
| T-078 | Metadata streaming: udp (metadata) | 7.13 | Mandatory | - | always |
| T-079 | Metadata streaming: tcp (metadata) | 7.13 | Mandatory | - | always |
| T-080 | Metadata streaming: http (metadata) | 7.13 | Mandatory | - | always |
| T-081 | Metadata streaming: https (metadata) | 7.13 | Conditional | https | always |
| T-082 | Metadata streaming: websocket (metadata) | 7.13 | Conditional | websocket | always |
| T-083 | Metadata streaming: multicast (metadata) | 7.13 | Mandatory | - | always |
| T-084 | Metadata streaming: SetSynchronizationPoint (media2) | 7.13 | Mandatory | - | write |
| T-085 | Metadata profile configuration: GetProfiles (media2) | 7.14 | Mandatory | - | always |
| T-086 | Metadata profile configuration: GetMetadataConfigurations (media2) | 7.14 | Mandatory | - | always |
| T-087 | Metadata profile configuration: AddConfiguration (media2) | 7.14 | Mandatory | - | write |
| T-088 | Metadata profile configuration: RemoveConfiguration (media2) | 7.14 | Mandatory | - | write |
| T-089 | Metadata configuration: GetMetadataConfigurations (media2) | 7.15 | Mandatory | - | always |
| T-090 | Metadata configuration: GetMetadataConfigurationOptions (media2) | 7.15 | Mandatory | - | always |
| T-091 | Metadata configuration: SetMetadataConfiguration (media2) | 7.15 | Mandatory | - | write |
| T-092 | Imaging settings: GetVideoSources (deviceio) | 7.16 | Mandatory | - | always |
| T-093 | Imaging settings: GetImagingSettings (imaging) | 7.16 | Mandatory | - | always |
| T-094 | Imaging settings: GetOptions (imaging) | 7.16 | Mandatory | - | always |
| T-095 | Imaging settings: SetImagingSettings (imaging) | 7.16 | Mandatory | - | write |
| T-096 | Tampering: VideoSource/ImageTooBlurry/ImagingService (topic) | 7.17 | Mandatory (one of tampering) | - | always |
| T-097 | Tampering: VideoSource/ImageTooBlurry/AnalyticsService (topic) | 7.17 | Mandatory (one of tampering) | - | always |
| T-098 | Tampering: VideoSource/ImageTooDark/ImagingService (topic) | 7.17 | Mandatory (one of tampering) | - | always |
| T-099 | Tampering: VideoSource/ImageTooDark/AnalyticsService (topic) | 7.17 | Mandatory (one of tampering) | - | always |
| T-100 | Tampering: VideoSource/ImageTooBright/ImagingService (topic) | 7.17 | Mandatory (one of tampering) | - | always |
| T-101 | Tampering: VideoSource/ImageTooBright/AnalyticsService (topic) | 7.17 | Mandatory (one of tampering) | - | always |
| T-102 | Tampering: VideoSource/GlobalSceneChange/ImagingService (topic) | 7.17 | Mandatory (one of tampering) | - | always |
| T-103 | Tampering: VideoSource/GlobalSceneChange/AnalyticsService (topic) | 7.17 | Mandatory (one of tampering) | - | always |
| T-104 | On-screen display: CreateOSD (media2) | 7.18 | Mandatory | - | write |
| T-105 | On-screen display: DeleteOSD (media2) | 7.18 | Mandatory | - | write |
| T-106 | On-screen display: GetOSDs (media2) | 7.18 | Mandatory | - | always |
| T-107 | On-screen display: GetOSDOptions (media2) | 7.18 | Mandatory | - | always |
| T-108 | On-screen display: SetOSD (media2) | 7.18 | Mandatory | - | write |
| T-109 | On-screen display: GetVideoSourceConfigurations (media2) | 7.18 | Mandatory | - | always |
| T-110 | On-screen display: CreateOSDImage (media2) | 7.18 | Conditional | osd_image | write |
| T-111 | JPEG snapshot: GetSnapshotUri (media2) | 7.19 | Mandatory | - | always |
| T-112 | Motion alarm events: VideoSource/MotionAlarm (topic) | 7.20 | Mandatory | - | always |
| T-113 | Absolute PTZ move: AbsoluteMove (ptz) | 7.21 | Conditional | ptz_absolute | move |
| T-114 | Absolute PTZ move: GetStatus (ptz) | 7.21 | Conditional | ptz_absolute | always |
| T-115 | Continuous PTZ move: ContinuousMove (ptz) | 7.22 | Conditional | ptz_continuous | move |
| T-116 | Continuous PTZ move: Stop (ptz) | 7.22 | Conditional | ptz_continuous | move |
| T-117 | Continuous PTZ move: GetStatus (ptz) | 7.22 | Conditional | ptz_continuous | always |
| T-118 | PTZ profile configuration: GetProfiles (media2) | 8.1 | Conditional | ptz | always |
| T-119 | PTZ profile configuration: GetCompatibleConfigurations (ptz) | 8.1 | Conditional | ptz | always |
| T-120 | PTZ profile configuration: AddConfiguration (media2) | 8.1 | Conditional | ptz | write |
| T-121 | PTZ profile configuration: RemoveConfiguration (media2) | 8.1 | Conditional | ptz | write |
| T-122 | PTZ configuration: GetNodes (ptz) | 8.2 | Conditional | ptz | always |
| T-123 | PTZ configuration: GetNode (ptz) | 8.2 | Conditional | ptz | always |
| T-124 | PTZ configuration: GetConfigurationOptions (ptz) | 8.2 | Conditional | ptz | always |
| T-125 | PTZ configuration: SetConfiguration (ptz) | 8.2 | Conditional | ptz | write |
| T-126 | PTZ presets: GetPresets (ptz) | 8.3 | Conditional | ptz_presets | always |
| T-127 | PTZ presets: SetPreset (ptz) | 8.3 | Conditional | ptz_presets | move |
| T-128 | PTZ presets: GotoPreset (ptz) | 8.3 | Conditional | ptz_presets | move |
| T-129 | PTZ presets: RemovePreset (ptz) | 8.3 | Conditional | ptz_presets | move |
| T-130 | PTZ home position: SetHomePosition (ptz) | 8.4 | Conditional | ptz_home | disruptive |
| T-131 | PTZ home position: GotoHomePosition (ptz) | 8.4 | Conditional | ptz_home | move |
| T-132 | Analytics profile configuration: GetProfiles (media2) | 8.5 | Conditional | analytics | always |
| T-133 | Analytics profile configuration: GetAnalyticsConfigurations (media2) | 8.5 | Conditional | analytics | always |
| T-134 | Analytics profile configuration: AddConfiguration (media2) | 8.5 | Conditional | analytics | write |
| T-135 | Analytics profile configuration: RemoveConfiguration (media2) | 8.5 | Conditional | analytics | write |
| T-136 | Motion region detector: GetSupportedRules (analytics) | 8.6 | Conditional | motion_region | always |
| T-137 | Motion region detector: GetRules (analytics) | 8.6 | Conditional | motion_region | always |
| T-138 | Motion region detector: GetRuleOptions (analytics) | 8.6 | Conditional | motion_region | always |
| T-139 | Motion region detector: CreateRules (analytics) | 8.6 | Conditional | motion_region | write |
| T-140 | Motion region detector: ModifyRules (analytics) | 8.6 | Conditional | motion_region | write |
| T-141 | Motion region detector: DeleteRules (analytics) | 8.6 | Conditional | motion_region | write |
| T-142 | Motion region detector: RuleEngine/MotionRegionDetector/Motion (topic) | 8.6 | Conditional | motion_region | always |
| T-143 | Video source mode: GetVideoSources (deviceio) | 8.7 | Conditional | video_source_mode | always |
| T-144 | Video source mode: GetVideoSourceModes (media2) | 8.7 | Conditional | video_source_mode | always |
| T-145 | Video source mode: SetVideoSourceMode (media2) | 8.7 | Conditional | video_source_mode | disruptive |
| T-146 | NTP: GetNTP (device) | 8.8 | Conditional | ntp | always |
| T-147 | NTP: SetNTP (device) | 8.8 | Conditional | ntp | write |
| T-148 | Audio streaming: GetProfiles (media2) | 8.9 | Conditional | audio | always |
| T-149 | Audio streaming: GetStreamUri (media2) | 8.9 | Conditional | audio | always |
| T-150 | Audio streaming: g711 (stream) | 8.9 | Conditional (one of audio_codec) | audio | always |
| T-151 | Audio streaming: aac (stream) | 8.9 | Conditional (one of audio_codec) | audio | always |
| T-152 | Audio streaming: udp (audio) | 8.9 | Conditional | audio | always |
| T-153 | Audio streaming: tcp (audio) | 8.9 | Conditional | audio | always |
| T-154 | Audio streaming: http (audio) | 8.9 | Conditional | audio | always |
| T-155 | Audio streaming: https (audio) | 8.9 | Conditional | audio, https | always |
| T-156 | Audio streaming: websocket (audio) | 8.9 | Conditional | audio, websocket | always |
| T-157 | Audio streaming: multicast (audio) | 8.9 | Conditional | audio | always |
| T-158 | Audio profile configuration: GetProfiles (media2) | 8.10 | Conditional | audio | always |
| T-159 | Audio profile configuration: GetAudioSourceConfigurations (media2) | 8.10 | Conditional | audio | always |
| T-160 | Audio profile configuration: AddConfiguration (media2) | 8.10 | Conditional | audio | write |
| T-161 | Audio profile configuration: GetAudioEncoderConfigurations (media2) | 8.10 | Conditional | audio | always |
| T-162 | Audio profile configuration: RemoveConfiguration (media2) | 8.10 | Conditional | audio | write |
| T-163 | Audio profile configuration: GetAudioSources (deviceio) | 8.10 | Conditional | audio | always |
| T-164 | Audio encoder configuration: GetAudioEncoderConfigurations (media2) | 8.11 | Conditional | audio | always |
| T-165 | Audio encoder configuration: GetAudioEncoderConfigurationOptions (media2) | 8.11 | Conditional | audio | always |
| T-166 | Audio encoder configuration: SetAudioEncoderConfiguration (media2) | 8.11 | Conditional | audio | write |
| T-167 | Audio backchannel: GetProfiles (media2) | 8.12 | Conditional | audio_out | always |
| T-168 | Audio backchannel: GetStreamUri (media2) | 8.12 | Conditional | audio_out | always |
| T-169 | Audio backchannel: GetAudioDecoderConfigurationOptions (media2) | 8.12 | Conditional | audio_out | always |
| T-170 | Audio backchannel: rtsp (backchannel) | 8.12 | Conditional | audio_out | always |
| T-171 | Audio backchannel: udp (backchannel) | 8.12 | Conditional | audio_out | always |
| T-172 | Audio backchannel: tcp (backchannel) | 8.12 | Conditional | audio_out | always |
| T-173 | Audio backchannel: http (backchannel) | 8.12 | Conditional | audio_out | always |
| T-174 | Audio backchannel: https (backchannel) | 8.12 | Conditional | audio_out, https | always |
| T-175 | Audio backchannel: websocket (backchannel) | 8.12 | Conditional | audio_out, websocket | always |
| T-176 | Audio output profile: GetProfiles (media2) | 8.13 | Conditional | audio_out | always |
| T-177 | Audio output profile: GetAudioOutputConfigurations (media2) | 8.13 | Conditional | audio_out | always |
| T-178 | Audio output profile: AddConfiguration (media2) | 8.13 | Conditional | audio_out | write |
| T-179 | Audio output profile: GetAudioDecoderConfigurations (media2) | 8.13 | Conditional | audio_out | always |
| T-180 | Audio output profile: RemoveConfiguration (media2) | 8.13 | Conditional | audio_out | write |
| T-181 | Audio output profile: GetAudioOutputs (deviceio) | 8.13 | Conditional | audio_out | always |
| T-182 | Focus control: GetVideoSources (deviceio) | 8.14 | Conditional | focus | always |
| T-183 | Focus control: GetMoveOptions (imaging) | 8.14 | Conditional | focus | always |
| T-184 | Focus control: Move (imaging) | 8.14 | Conditional | focus | move |
| T-185 | Focus control: Stop (imaging) | 8.14 | Conditional | focus | move |
| T-186 | Focus control: GetStatus (imaging) | 8.14 | Conditional | focus | always |
| T-187 | Relay outputs: GetRelayOutputs (deviceio) | 8.15 | Conditional | relay | always |
| T-188 | Relay outputs: GetRelayOutputOptions (deviceio) | 8.15 | Conditional | relay | always |
| T-189 | Relay outputs: SetRelayOutputSettings (deviceio) | 8.15 | Conditional | relay | disruptive |
| T-190 | Relay outputs: SetRelayOutputState (deviceio) | 8.15 | Conditional | relay | disruptive |
| T-191 | Relay outputs: Device/Trigger/Relay (topic) | 8.15 | Conditional | relay | always |
| T-192 | Digital inputs: GetDigitalInputs (deviceio) | 8.16 | Conditional | digital_input | always |
| T-193 | Digital inputs: GetDigitalInputConfigurationOptions (deviceio) | 8.16 | Conditional | digital_input | always |
| T-194 | Digital inputs: SetDigitalInputConfigurations (deviceio) | 8.16 | Conditional | digital_input | disruptive |
| T-195 | Digital inputs: Device/Trigger/DigitalInput (topic) | 8.16 | Conditional | digital_input | always |
| T-196 | Auxiliary commands: SendAuxiliaryCommand (device) | 8.17 | Conditional | device_aux | disruptive |

## Profile M (93 tests)

| Test ID | Test name | Section | Level | Only if device has | Run |
|---|---|---|---|---|---|
| M-001 | User authentication: digest (auth) | 7.1 | Mandatory | - | always |
| M-002 | Capabilities: GetServices (device) | 7.2 | Mandatory | - | always |
| M-003 | Capabilities: GetServiceCapabilities (device) | 7.2 | Mandatory | - | always |
| M-004 | Capabilities: GetServiceCapabilities (analytics) | 7.2 | Mandatory | - | always |
| M-005 | Capabilities: GetServiceCapabilities (media2) | 7.2 | Mandatory | - | always |
| M-006 | Capabilities: GetServiceCapabilities (events) | 7.2 | Conditional | events | always |
| M-007 | Discovery: probe (discovery) | 7.3 | Optional | - | always |
| M-008 | Discovery: GetDiscoveryMode (device) | 7.3 | Optional | - | always |
| M-009 | Discovery: SetDiscoveryMode (device) | 7.3 | Optional | - | write |
| M-010 | Discovery: GetScopes (device) | 7.3 | Mandatory | - | always |
| M-011 | Discovery: SetScopes (device) | 7.3 | Optional | - | write |
| M-012 | Discovery: AddScopes (device) | 7.3 | Optional | - | write |
| M-013 | Discovery: RemoveScopes (device) | 7.3 | Optional | - | write |
| M-014 | Discovery: M (scope) | 7.3 | Mandatory | - | always |
| M-015 | System: GetDeviceInformation (device) | 7.4 | Mandatory | - | always |
| M-016 | System: GetSystemDateAndTime (device) | 7.4 | Mandatory | - | always |
| M-017 | System: SystemReboot (device) | 7.4 | Mandatory | - | disruptive |
| M-018 | Metadata streaming: GetProfiles (media2) | 7.5 | Mandatory | - | always |
| M-019 | Metadata streaming: GetStreamUri (media2) | 7.5 | Mandatory | - | always |
| M-020 | Metadata streaming: rtsp (metadata) | 7.5 | Mandatory | - | always |
| M-021 | Metadata streaming: udp (metadata) | 7.5 | Mandatory | - | always |
| M-022 | Metadata streaming: tcp (metadata) | 7.5 | Mandatory | - | always |
| M-023 | Metadata streaming: http (metadata) | 7.5 | Mandatory | - | always |
| M-024 | Metadata streaming: https (metadata) | 7.5 | Conditional | https | always |
| M-025 | Metadata streaming: SetSynchronizationPoint (media2) | 7.5 | Mandatory | - | write |
| M-026 | Metadata information: GetSupportedMetadata (analytics) | 7.6 | Mandatory | - | always |
| M-027 | Metadata profile configuration: GetProfiles (media2) | 7.7 | Mandatory | - | always |
| M-028 | Metadata profile configuration: GetVideoSourceConfigurations (media2) | 7.7 | Mandatory | - | always |
| M-029 | Metadata profile configuration: GetMetadataConfigurations (media2) | 7.7 | Mandatory | - | always |
| M-030 | Metadata profile configuration: AddConfiguration (media2) | 7.7 | Mandatory | - | write |
| M-031 | Metadata profile configuration: RemoveConfiguration (media2) | 7.7 | Mandatory | - | write |
| M-032 | Metadata profile configuration: Media/ProfileChanged (topic) | 7.7 | Conditional | events | always |
| M-033 | Metadata configuration: GetMetadataConfigurations (media2) | 7.8 | Mandatory | - | always |
| M-034 | Metadata configuration: GetMetadataConfigurationOptions (media2) | 7.8 | Mandatory | - | always |
| M-035 | Metadata configuration: SetMetadataConfiguration (media2) | 7.8 | Mandatory | - | write |
| M-036 | Metadata configuration: Media/ConfigurationChanged (topic) | 7.8 | Conditional | events | always |
| M-037 | Analytics profile configuration: GetProfiles (media2) | 7.9 | Mandatory | - | always |
| M-038 | Analytics profile configuration: GetAnalyticsConfigurations (media2) | 7.9 | Mandatory | - | always |
| M-039 | Analytics profile configuration: AddConfiguration (media2) | 7.9 | Mandatory | - | write |
| M-040 | Analytics profile configuration: RemoveConfiguration (media2) | 7.9 | Mandatory | - | write |
| M-041 | Analytics module configuration: GetSupportedAnalyticsModules (analytics) | 7.10 | Mandatory | - | always |
| M-042 | Analytics module configuration: GetAnalyticsModules (analytics) | 7.10 | Mandatory | - | always |
| M-043 | Analytics module configuration: CreateAnalyticsModules (analytics) | 7.10 | Mandatory | - | write |
| M-044 | Analytics module configuration: DeleteAnalyticsModules (analytics) | 7.10 | Mandatory | - | write |
| M-045 | Analytics module configuration: GetAnalyticsModuleOptions (analytics) | 7.10 | Conditional | module_options | always |
| M-046 | Analytics module configuration: ModifyAnalyticsModules (analytics) | 7.10 | Conditional | modify_modules | write |
| M-047 | Media profile management: CreateProfile (media2) | 8.1 | Conditional | profile_management | write |
| M-048 | Media profile management: DeleteProfile (media2) | 8.1 | Conditional | profile_management | write |
| M-049 | Video streaming: GetProfiles (media2) | 8.2 | Conditional | video | always |
| M-050 | Video streaming: GetStreamUri (media2) | 8.2 | Conditional | video | always |
| M-051 | Video streaming: h264 (stream) | 8.2 | Conditional (one of video_codec) | video | always |
| M-052 | Video streaming: h265 (stream) | 8.2 | Conditional (one of video_codec) | video | always |
| M-053 | Video streaming: udp (video) | 8.2 | Conditional | video | always |
| M-054 | Video streaming: tcp (video) | 8.2 | Conditional | video | always |
| M-055 | Video streaming: http (video) | 8.2 | Conditional | video | always |
| M-056 | Video streaming: https (video) | 8.2 | Conditional | video, https | always |
| M-057 | Video streaming: SetSynchronizationPoint (media2) | 8.2 | Conditional | video | write |
| M-058 | Video streaming: rtsps (video) | 8.2 | Optional | video | always |
| M-059 | Image sending: ImageURI (meta) | 8.3 | Conditional (one of image) | image_sending | always |
| M-060 | Image sending: ImageBase64 (meta) | 8.3 | Conditional (one of image) | image_sending | always |
| M-061 | Events via pull point: SetSynchronizationPoint (events) | 8.4 | Conditional | events | always |
| M-062 | Events via pull point: CreatePullPointSubscription (events) | 8.4 | Conditional | events | always |
| M-063 | Events via pull point: PullMessages (events) | 8.4 | Conditional | events | always |
| M-064 | Events via pull point: GetEventProperties (events) | 8.4 | Conditional | events | always |
| M-065 | Events via pull point: Unsubscribe (events) | 8.4 | Conditional | events | always |
| M-066 | Events via pull point: TopicFilter (events) | 8.4 | Conditional | events | always |
| M-067 | Events via pull point: MessageContentFilter (events) | 8.4 | Conditional | events | always |
| M-068 | Events via MQTT: GetEventBrokers (events) | 8.5 | Conditional | mqtt | always |
| M-069 | Events via MQTT: AddEventBroker (events) | 8.5 | Conditional | mqtt | write |
| M-070 | Events via MQTT: DeleteEventBroker (events) | 8.5 | Conditional | mqtt | write |
| M-071 | Events via MQTT: GetEventProperties (events) | 8.5 | Conditional | mqtt | always |
| M-072 | Events via MQTT: MQTTPublish (events) | 8.5 | Conditional | mqtt | write |
| M-073 | Rule configuration: GetSupportedRules (analytics) | 8.6 | Conditional | rules | always |
| M-074 | Rule configuration: GetRules (analytics) | 8.6 | Conditional | rules | always |
| M-075 | Rule configuration: CreateRules (analytics) | 8.6 | Conditional | rules | write |
| M-076 | Rule configuration: DeleteRules (analytics) | 8.6 | Conditional | rules | write |
| M-077 | Rule configuration: GetRuleOptions (analytics) | 8.6 | Conditional | rules, rule_options | always |
| M-078 | Rule configuration: ModifyRules (analytics) | 8.6 | Conditional | rules, modify_rules | write |
| M-079 | Object classification: Class (meta) | 8.7 | Conditional | class_metadata | always |
| M-080 | Human face metadata: HumanFace (meta) | 8.8 | Conditional | face_metadata | always |
| M-081 | Human body metadata: HumanBody (meta) | 8.9 | Conditional | body_metadata | always |
| M-082 | Vehicle metadata: VehicleInfo (meta) | 8.10 | Conditional | vehicle_metadata | always |
| M-083 | License plate metadata: LicensePlateInfo (meta) | 8.11 | Conditional | plate_metadata | always |
| M-084 | Geolocation metadata: GeoLocation (meta) | 8.12 | Conditional | geo_metadata | always |
| M-085 | Face recognition event: GetEventProperties (events) | 8.13 | Conditional | face_recognition | always |
| M-086 | Face recognition event: GetSupportedRules (analytics) | 8.13 | Conditional | face_recognition | always |
| M-087 | Face recognition event: RuleEngine/Recognition/Face (topic) | 8.13 | Conditional | face_recognition | always |
| M-088 | License plate recognition event: GetEventProperties (events) | 8.14 | Conditional | plate_recognition | always |
| M-089 | License plate recognition event: GetSupportedRules (analytics) | 8.14 | Conditional | plate_recognition | always |
| M-090 | License plate recognition event: RuleEngine/Recognition/LicensePlate (topic) | 8.14 | Conditional | plate_recognition | always |
| M-091 | Line crossing counter: GetEventProperties (events) | 8.15 | Conditional | line_counting | always |
| M-092 | Line crossing counter: GetSupportedRules (analytics) | 8.15 | Conditional | line_counting | always |
| M-093 | Line crossing counter: RuleEngine/CountAggregation/Counter (topic) | 8.15 | Conditional | line_counting | always |
