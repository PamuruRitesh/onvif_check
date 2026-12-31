"""Requirement tables transcribed from the ONVIF specifications.

Sources: Profile S v1.3 (2019), G v1.1 (2025), T v1.0 (2018), M v1.0 (2021), Core.xml.
M = mandatory, C = conditional, O = optional.

A section is (number, title, level, feature, rows). level 'C' sections apply only when the
device has `feature`. A row is "check:LEVEL" or "check:LEVEL:qualifier":
  qualifier "?name"  row applies only if the device has feature `name`
  qualifier "|name"  at least one row of group `name` must pass
"""

def _r(service, level, names):
    return " ".join(f"{service}.{n}:{level}" for n in names.split())

# ---- function families shared by Profile S and Profile G (Media ver10) ------
_PROFILE_CFG = _r("media", "M", "GetProfiles GetProfile CreateProfile DeleteProfile")
_VSRC = _r("media", "M", "GetVideoSources GetVideoSourceConfigurations GetVideoSourceConfiguration "
           "GetCompatibleVideoSourceConfigurations GetVideoSourceConfigurationOptions SetVideoSourceConfiguration "
           "AddVideoSourceConfiguration RemoveVideoSourceConfiguration")
_VENC = _r("media", "M", "GetVideoEncoderConfigurations GetVideoEncoderConfiguration GetCompatibleVideoEncoderConfigurations "
           "GetVideoEncoderConfigurationOptions SetVideoEncoderConfiguration AddVideoEncoderConfiguration "
           "RemoveVideoEncoderConfiguration GetGuaranteedNumberOfVideoEncoderInstances")
_META = _r("media", "M", "GetMetadataConfigurations GetMetadataConfiguration GetCompatibleMetadataConfigurations "
           "GetMetadataConfigurationOptions SetMetadataConfiguration AddMetadataConfiguration RemoveMetadataConfiguration")
_AUDIO = _r("media", "M", "GetAudioSources GetAudioSourceConfigurations GetAudioSourceConfiguration "
            "GetCompatibleAudioSourceConfigurations GetAudioSourceConfigurationOptions SetAudioSourceConfiguration "
            "AddAudioSourceConfiguration RemoveAudioSourceConfiguration GetAudioEncoderConfigurations "
            "GetAudioEncoderConfiguration GetCompatibleAudioEncoderConfigurations GetAudioEncoderConfigurationOptions "
            "SetAudioEncoderConfiguration AddAudioEncoderConfiguration RemoveAudioEncoderConfiguration")
_DISCOVERY = "discovery.probe:M " + _r("device", "M", "GetDiscoveryMode SetDiscoveryMode GetScopes SetScopes AddScopes RemoveScopes")
_NETWORK = _r("device", "M", "GetHostname SetHostname GetDNS SetDNS GetNetworkInterfaces SetNetworkInterfaces "
              "GetNetworkProtocols SetNetworkProtocols GetNetworkDefaultGateway SetNetworkDefaultGateway")
_SYSTEM = _r("device", "M", "GetDeviceInformation GetSystemDateAndTime SetSystemDateAndTime SetSystemFactoryDefault SystemReboot")
_USERS = _r("device", "M", "GetUsers CreateUsers DeleteUsers SetUser")
_PULL = (_r("events", "M", "SetSynchronizationPoint CreatePullPointSubscription PullMessages GetEventProperties Unsubscribe")
         + " events.TopicFilter:M events.MessageContentFilter:M")

PROFILE_S = [
    ("7.1", "User authentication", "M", None, "auth.wsse:M auth.digest:O"),
    ("7.2", "Capabilities", "M", None, _r("device", "M", "GetCapabilities GetWsdlUrl")),
    ("7.3", "Discovery", "M", None, _DISCOVERY),
    ("7.4", "Network configuration", "M", None, _NETWORK),
    ("7.5", "System", "M", None, _SYSTEM),
    ("7.6", "User handling", "M", None, _USERS),
    ("7.7", "Event handling", "M", None, _PULL + " " + _r("events", "M", "Notify Subscribe Renew")),
    ("7.8", "Video streaming", "M", None, "media.GetProfiles:M media.GetStreamUri:M stream.rtsp:M"),
    ("7.9", "Video streaming MJPEG", "M", None, "stream.mjpeg:M stream.jpeg_extension:C:?jpeg_extension"),
    ("7.10", "Video encoder configuration", "M", None, _VENC),
    ("7.11", "Media profile configuration", "M", None, _PROFILE_CFG),
    ("7.12", "Video source configuration", "M", None, _VSRC),
    ("7.13", "Metadata configuration", "M", None, _META),
    ("8.1", "MPEG4 streaming", "C", "mpeg4", "stream.mpeg4:M media.SetSynchronizationPoint:M"),
    ("8.2", "H.264 streaming", "C", "h264", "stream.h264:M media.SetSynchronizationPoint:M"),
    ("8.3", "PTZ", "C", "ptz", _r("media", "M", "AddPTZConfiguration RemovePTZConfiguration") + " " +
     _r("ptz", "M", "GetNodes GetNode GetConfigurations GetConfiguration GetConfigurationOptions SetConfiguration ContinuousMove Stop GetStatus")),
    ("8.4", "PTZ absolute positioning", "C", "ptz_absolute", "ptz.AbsoluteMove:M"),
    ("8.5", "PTZ relative positioning", "C", "ptz_relative", "ptz.RelativeMove:M"),
    ("8.6", "PTZ presets", "C", "ptz_presets", _r("ptz", "M", "SetPreset GetPresets GotoPreset RemovePreset")),
    ("8.7", "PTZ home position", "C", "ptz_home", "ptz.GotoHomePosition:M ptz.SetHomePosition:C:?ptz_configurable_home"),
    ("8.8", "PTZ auxiliary command", "C", "ptz_aux", "ptz.SendAuxiliaryCommand:M"),
    ("8.9", "Audio streaming", "C", "audio", _AUDIO),
    ("8.10", "Audio G.726", "C", "g726", "stream.g726:M"),
    ("8.11", "Audio AAC", "C", "aac", "stream.aac:M"),
    ("8.12", "Multicast streaming", "C", "multicast", _r("media", "M", "StartMulticastStreaming StopMulticastStreaming")),
    ("8.13", "Relay outputs", "C", "relay", _r("device", "M", "GetRelayOutputs SetRelayOutputSettings SetRelayOutputState")),
    ("8.14", "NTP", "C", "ntp", _r("device", "M", "GetNTP SetNTP")),
    ("8.15", "Dynamic DNS", "C", "dynamic_dns", _r("device", "M", "GetDynamicDNS SetDynamicDNS")),
    ("8.16", "Zero configuration", "C", "zero_config", _r("device", "M", "GetZeroConfiguration SetZeroConfiguration")),
    ("8.17", "IP address filtering", "C", "ip_filter",
     _r("device", "M", "GetIPAddressFilter SetIPAddressFilter AddIPAddressFilter RemoveIPAddressFilter")),
]

PROFILE_G = [
    ("7.1", "Security", "M", None, "auth.digest:M"),
    ("7.2", "Capabilities", "M", None,
     "device.GetServices:M device.GetServiceCapabilities:M device.GetWsdlUrl:M recording.GetServiceCapabilities:M "
     "replay.GetServiceCapabilities:M search.GetServiceCapabilities:M events.GetServiceCapabilities:M "
     "receiver.GetServiceCapabilities:C:?receiver media.GetServiceCapabilities:C:?onboard_source"),
    ("7.3", "Recording search", "M", None,
     _r("search", "M", "GetRecordingSummary GetRecordingInformation GetMediaAttributes FindRecordings "
        "GetRecordingSearchResults FindEvents GetEventSearchResults EndSearch") +
     " topic.tns1:RecordingHistory/Recording/State:M topic.tns1:RecordingHistory/Track/State:M search.XPathDialect:M"),
    ("7.4", "Replay control", "M", None,
     _r("replay", "M", "GetReplayUri GetReplayConfiguration SetReplayConfiguration") + " stream.replay:M"),
    ("8.1", "Dynamic recordings", "C", "dynamic_recordings", _r("recording", "M", "CreateRecording DeleteRecording")),
    ("8.1.4", "Dynamic tracks", "C", "dynamic_tracks", _r("recording", "M", "CreateTrack DeleteTrack")),
    ("9.1", "Recording control", "M", None,
     _r("recording", "M", "GetRecordings CreateRecordingJob DeleteRecordingJob GetRecordingJobs GetRecordingJobState "
        "SetRecordingJobMode GetRecordingOptions") + " topic.tns1:RecordingConfig/JobState:M"),
    ("9.1.4", "On-board media source", "C", "onboard_source", " ".join([_PROFILE_CFG, _VSRC, _VENC, _META])),
    ("9.1.4a", "On-board audio source", "C", "onboard_audio", _AUDIO),
    ("9.1.5", "Receiver as source", "C", "receiver",
     _r("receiver", "M", "GetReceivers GetReceiver CreateReceiver DeleteReceiver ConfigureReceiver SetReceiverMode GetReceiverState")),
    ("9.2", "Recording and job configuration", "M", None,
     _r("recording", "M", "GetRecordingConfiguration SetRecordingConfiguration GetTrackConfiguration "
        "SetTrackConfiguration GetRecordingJobConfiguration SetRecordingJobConfiguration")),
    ("9.3", "Discovery", "M", None, _DISCOVERY + " scope.G:M"),
    ("9.4", "Network configuration", "M", None, _NETWORK),
    ("9.5", "System", "M", None, _SYSTEM),
    ("9.6", "User handling", "M", None, _USERS),
    ("9.7", "Event handling", "M", None, _PULL + " events.Renew:M"),
]

_M2SYNC = "media2.GetProfiles:M media2.GetStreamUri:M"
_TRANSPORT = ("{p}.udp:M {p}.tcp:M {p}.http:M {p}.https:C:?https {p}.websocket:C:?websocket "
              "{p}.multicast:M")
PROFILE_T = [
    ("7.1", "User authentication", "M", None, "auth.digest:M"),
    ("7.2", "Capabilities", "M", None,
     "device.GetServices:M device.GetServiceCapabilities:M device.GetWsdlUrl:M events.GetServiceCapabilities:M "
     "media2.GetServiceCapabilities:M imaging.GetServiceCapabilities:M ptz.GetServiceCapabilities:C:?ptz "
     "deviceio.GetServiceCapabilities:M analytics.GetServiceCapabilities:C:?analytics"),
    ("7.3", "Discovery", "M", None, _DISCOVERY + " scope.T:M"),
    ("7.4", "Network configuration", "M", None, _NETWORK),
    ("7.5", "System", "M", None, _SYSTEM),
    ("7.6", "User handling", "M", None, _USERS),
    ("7.7", "Event handling", "M", None, _PULL),
    ("7.8", "Media profile management", "M", None,
     _r("media2", "M", "CreateProfile DeleteProfile GetVideoSourceConfigurations GetVideoEncoderInstances") +
     " topic.tns1:Media/ProfileChanged:M"),
    ("7.9", "Video streaming", "M", None,
     _M2SYNC + " stream.h264:M:|video_codec stream.h265:M:|video_codec " + _TRANSPORT.format(p="video") +
     " media2.SetSynchronizationPoint:M video.rtsps:O"),
    ("7.10", "Video profile configuration", "M", None,
     _r("media2", "M", "GetProfiles GetVideoSourceConfigurations GetVideoEncoderConfigurations AddConfiguration RemoveConfiguration") +
     " deviceio.GetVideoSources:M"),
    ("7.11", "Video source configuration", "M", None,
     _r("media2", "M", "GetVideoSourceConfigurations GetVideoSourceConfigurationOptions SetVideoSourceConfiguration") +
     " topic.tns1:Media/ConfigurationChanged:M"),
    ("7.12", "Video encoder configuration", "M", None,
     _r("media2", "M", "GetVideoEncoderConfigurations GetVideoEncoderConfigurationOptions SetVideoEncoderConfiguration")),
    ("7.13", "Metadata streaming", "M", None,
     _M2SYNC + " metadata.rtsp:M " + _TRANSPORT.format(p="metadata") + " media2.SetSynchronizationPoint:M"),
    ("7.14", "Metadata profile configuration", "M", None,
     _r("media2", "M", "GetProfiles GetMetadataConfigurations AddConfiguration RemoveConfiguration")),
    ("7.15", "Metadata configuration", "M", None,
     _r("media2", "M", "GetMetadataConfigurations GetMetadataConfigurationOptions SetMetadataConfiguration")),
    ("7.16", "Imaging settings", "M", None,
     "deviceio.GetVideoSources:M " + _r("imaging", "M", "GetImagingSettings GetOptions SetImagingSettings")),
    ("7.17", "Tampering", "M", None, " ".join(
        f"topic.tns1:VideoSource/{n}/{s}:M:|tampering" for n in ("ImageTooBlurry", "ImageTooDark", "ImageTooBright", "GlobalSceneChange")
        for s in ("ImagingService", "AnalyticsService"))),
    ("7.18", "On-screen display", "M", None,
     _r("media2", "M", "CreateOSD DeleteOSD GetOSDs GetOSDOptions SetOSD GetVideoSourceConfigurations") +
     " media2.CreateOSDImage:C:?osd_image"),
    ("7.19", "JPEG snapshot", "M", None, "media2.GetSnapshotUri:M"),
    ("7.20", "Motion alarm events", "M", None, "topic.tns1:VideoSource/MotionAlarm:M"),
    ("7.21", "Absolute PTZ move", "C", "ptz_absolute", "ptz.AbsoluteMove:M ptz.GetStatus:M"),
    ("7.22", "Continuous PTZ move", "C", "ptz_continuous", "ptz.ContinuousMove:M ptz.Stop:M ptz.GetStatus:M"),
    ("8.1", "PTZ profile configuration", "C", "ptz",
     "media2.GetProfiles:M ptz.GetCompatibleConfigurations:M media2.AddConfiguration:M media2.RemoveConfiguration:M"),
    ("8.2", "PTZ configuration", "C", "ptz", _r("ptz", "M", "GetNodes GetNode GetConfigurationOptions SetConfiguration")),
    ("8.3", "PTZ presets", "C", "ptz_presets", _r("ptz", "M", "GetPresets SetPreset GotoPreset RemovePreset")),
    ("8.4", "PTZ home position", "C", "ptz_home", _r("ptz", "M", "SetHomePosition GotoHomePosition")),
    ("8.5", "Analytics profile configuration", "C", "analytics",
     _r("media2", "M", "GetProfiles GetAnalyticsConfigurations AddConfiguration RemoveConfiguration")),
    ("8.6", "Motion region detector", "C", "motion_region",
     _r("analytics", "M", "GetSupportedRules GetRules GetRuleOptions CreateRules ModifyRules DeleteRules") +
     " topic.tns1:RuleEngine/MotionRegionDetector/Motion:M"),
    ("8.7", "Video source mode", "C", "video_source_mode",
     "deviceio.GetVideoSources:M media2.GetVideoSourceModes:M media2.SetVideoSourceMode:M"),
    ("8.8", "NTP", "C", "ntp", _r("device", "M", "GetNTP SetNTP")),
    ("8.9", "Audio streaming", "C", "audio",
     _M2SYNC + " stream.g711:M:|audio_codec stream.aac:M:|audio_codec " + _TRANSPORT.format(p="audio")),
    ("8.10", "Audio profile configuration", "C", "audio",
     _r("media2", "M", "GetProfiles GetAudioSourceConfigurations AddConfiguration GetAudioEncoderConfigurations RemoveConfiguration") +
     " deviceio.GetAudioSources:M"),
    ("8.11", "Audio encoder configuration", "C", "audio",
     _r("media2", "M", "GetAudioEncoderConfigurations GetAudioEncoderConfigurationOptions SetAudioEncoderConfiguration")),
    ("8.12", "Audio backchannel", "C", "audio_out",
     _M2SYNC + " media2.GetAudioDecoderConfigurationOptions:M backchannel.rtsp:M backchannel.udp:M "
     "backchannel.tcp:M backchannel.http:M backchannel.https:C:?https backchannel.websocket:C:?websocket"),
    ("8.13", "Audio output profile", "C", "audio_out",
     _r("media2", "M", "GetProfiles GetAudioOutputConfigurations AddConfiguration GetAudioDecoderConfigurations RemoveConfiguration") +
     " deviceio.GetAudioOutputs:M"),
    ("8.14", "Focus control", "C", "focus",
     "deviceio.GetVideoSources:M " + _r("imaging", "M", "GetMoveOptions Move Stop GetStatus")),
    ("8.15", "Relay outputs", "C", "relay",
     _r("deviceio", "M", "GetRelayOutputs GetRelayOutputOptions SetRelayOutputSettings SetRelayOutputState") +
     " topic.tns1:Device/Trigger/Relay:M"),
    ("8.16", "Digital inputs", "C", "digital_input",
     _r("deviceio", "M", "GetDigitalInputs GetDigitalInputConfigurationOptions SetDigitalInputConfigurations") +
     " topic.tns1:Device/Trigger/DigitalInput:M"),
    ("8.17", "Auxiliary commands", "C", "device_aux", "device.SendAuxiliaryCommand:M"),
]

PROFILE_M = [
    ("7.1", "User authentication", "M", None, "auth.digest:M"),
    ("7.2", "Capabilities", "M", None,
     "device.GetServices:M device.GetServiceCapabilities:M analytics.GetServiceCapabilities:M "
     "media2.GetServiceCapabilities:M events.GetServiceCapabilities:C:?events"),
    ("7.3", "Discovery", "M", None, "discovery.probe:O device.GetDiscoveryMode:O device.SetDiscoveryMode:O "
     "device.GetScopes:M device.SetScopes:O device.AddScopes:O device.RemoveScopes:O scope.M:M"),
    ("7.4", "System", "M", None, _r("device", "M", "GetDeviceInformation GetSystemDateAndTime SystemReboot")),
    ("7.5", "Metadata streaming", "M", None,
     _M2SYNC + " metadata.rtsp:M metadata.udp:M metadata.tcp:M metadata.http:M metadata.https:C:?https "
     "media2.SetSynchronizationPoint:M"),
    ("7.6", "Metadata information", "M", None, "analytics.GetSupportedMetadata:M"),
    ("7.7", "Metadata profile configuration", "M", None,
     _r("media2", "M", "GetProfiles GetVideoSourceConfigurations GetMetadataConfigurations AddConfiguration RemoveConfiguration") +
     " topic.tns1:Media/ProfileChanged:C:?events"),
    ("7.8", "Metadata configuration", "M", None,
     _r("media2", "M", "GetMetadataConfigurations GetMetadataConfigurationOptions SetMetadataConfiguration") +
     " topic.tns1:Media/ConfigurationChanged:C:?events"),
    ("7.9", "Analytics profile configuration", "M", None,
     _r("media2", "M", "GetProfiles GetAnalyticsConfigurations AddConfiguration RemoveConfiguration")),
    ("7.10", "Analytics module configuration", "M", None,
     _r("analytics", "M", "GetSupportedAnalyticsModules GetAnalyticsModules CreateAnalyticsModules DeleteAnalyticsModules") +
     " analytics.GetAnalyticsModuleOptions:C:?module_options analytics.ModifyAnalyticsModules:C:?modify_modules"),
    ("8.1", "Media profile management", "C", "profile_management", _r("media2", "M", "CreateProfile DeleteProfile")),
    ("8.2", "Video streaming", "C", "video",
     _M2SYNC + " stream.h264:M:|video_codec stream.h265:M:|video_codec video.udp:M video.tcp:M video.http:M "
     "video.https:C:?https media2.SetSynchronizationPoint:M video.rtsps:O"),
    ("8.3", "Image sending", "C", "image_sending", "meta.ImageURI:M:|image meta.ImageBase64:M:|image"),
    ("8.4", "Events via pull point", "C", "events", _PULL),
    ("8.5", "Events via MQTT", "C", "mqtt",
     _r("events", "M", "GetEventBrokers AddEventBroker DeleteEventBroker GetEventProperties") + " events.MQTTPublish:M"),
    ("8.6", "Rule configuration", "C", "rules",
     _r("analytics", "M", "GetSupportedRules GetRules CreateRules DeleteRules") +
     " analytics.GetRuleOptions:C:?rule_options analytics.ModifyRules:C:?modify_rules"),
    ("8.7", "Object classification", "C", "class_metadata", "meta.Class:M"),
    ("8.8", "Human face metadata", "C", "face_metadata", "meta.HumanFace:M"),
    ("8.9", "Human body metadata", "C", "body_metadata", "meta.HumanBody:M"),
    ("8.10", "Vehicle metadata", "C", "vehicle_metadata", "meta.VehicleInfo:M"),
    ("8.11", "License plate metadata", "C", "plate_metadata", "meta.LicensePlateInfo:M"),
    ("8.12", "Geolocation metadata", "C", "geo_metadata", "meta.GeoLocation:M"),
    ("8.13", "Face recognition event", "C", "face_recognition",
     "events.GetEventProperties:M analytics.GetSupportedRules:M topic.tns1:RuleEngine/Recognition/Face:M"),
    ("8.14", "License plate recognition event", "C", "plate_recognition",
     "events.GetEventProperties:M analytics.GetSupportedRules:M topic.tns1:RuleEngine/Recognition/LicensePlate:M"),
    ("8.15", "Line crossing counter", "C", "line_counting",
     "events.GetEventProperties:M analytics.GetSupportedRules:M topic.tns1:RuleEngine/CountAggregation/Counter:M"),
]

# ---- Core specification: Device and Event services --------------------------
def _core(level, feature, names, service="device"):
    return ("Core", f"{service} ({feature or 'all devices'})", level, feature,
            _r(service, "M" if level != "O" else "O", names))

CORE = [
    _core("M", None, "GetServices GetServiceCapabilities GetCapabilities GetHostname SetHostname GetDNS SetDNS "
          "GetNetworkInterfaces SetNetworkInterfaces GetNetworkProtocols SetNetworkProtocols GetNetworkDefaultGateway "
          "SetNetworkDefaultGateway GetDeviceInformation GetSystemDateAndTime SetSystemDateAndTime "
          "SetSystemFactoryDefault SystemReboot GetScopes SetScopes AddScopes RemoveScopes GetDiscoveryMode "
          "SetDiscoveryMode SetUser"),
    _core("M", None, "CreatePullPointSubscription PullMessages Unsubscribe GetEventProperties", "events"),
    _core("C", "user_config", "GetUsers CreateUsers DeleteUsers"),
    _core("C", "renew", "Renew", "events"),
    _core("C", "persistent_events", "Seek", "events"),
    _core("C", "hostname_dhcp", "SetHostnameFromDHCP"),
    _core("C", "ntp", "GetNTP SetNTP"),
    _core("C", "dynamic_dns", "GetDynamicDNS SetDynamicDNS"),
    _core("C", "zero_config", "GetZeroConfiguration SetZeroConfiguration"),
    _core("C", "ip_filter", "GetIPAddressFilter SetIPAddressFilter AddIPAddressFilter RemoveIPAddressFilter"),
    _core("C", "dot11", "GetDot11Capabilities GetDot11Status"),
    _core("C", "system_backup", "GetSystemBackup"),
    _core("C", "geo_location", "GetGeoLocation SetGeoLocation DeleteGeoLocation"),
    _core("C", "snmp", "GetSNMPConfiguration SetSNMPConfiguration"),
    _core("C", "access_policy", "GetAccessPolicy SetAccessPolicy"),
    _core("C", "remote_user", "GetRemoteUser SetRemoteUser"),
    _core("C", "password_complexity", "GetPasswordComplexityOptions GetPasswordComplexityConfiguration SetPasswordComplexityConfiguration"),
    _core("C", "password_history", "GetPasswordHistoryConfiguration SetPasswordHistoryConfiguration"),
    _core("C", "auth_failure_warnings", "GetAuthFailureWarningOptions GetAuthFailureWarningConfiguration SetAuthFailureWarningConfiguration"),
    _core("C", "storage_config", "GetStorageConfigurations CreateStorageConfiguration GetStorageConfiguration "
          "SetStorageConfiguration DeleteStorageConfiguration"),
    _core("O", None, "GetSystemLog GetSystemSupportInformation GetSystemUris GetEndpointReference GetWsdlUrl"),
]

PROFILES = {"Core": CORE, "S": PROFILE_S, "G": PROFILE_G, "T": PROFILE_T, "M": PROFILE_M}


def rows(profile):
    for section, title, level, feature, spec in PROFILES[profile]:
        for item in spec.split():
            parts = item.split(":")
            # topic rows contain ':' themselves (topic.tns1:...), so find the level from the right
            i = len(parts) - 1 if parts[-1] in ("M", "C", "O") else len(parts) - 2
            qual = parts[-1] if i == len(parts) - 2 else ""
            yield {"profile": profile, "section": section, "title": title, "section_level": level,
                   "feature": feature, "check": ":".join(parts[:i]), "level": parts[i],
                   "needs": qual[1:] if qual.startswith("?") else None,
                   "group": qual[1:] if qual.startswith("|") else None}
