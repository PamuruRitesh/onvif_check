#!/usr/bin/env python3
"""Regenerate onvif/services/*.py from the operation table below and onvif/profiles.py.

Table format:  Name(args) | summary | SOAP body
In a body, {arg} is XML-escaped and {!arg} is inserted as ready-made XML.
"""
import pathlib, re, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from onvif.profiles import PROFILES, rows

PREFIX = {"device": "tds", "events": "tev", "media": "trt", "media2": "tr2", "ptz": "tptz", "imaging": "timg",
          "analytics": "tan", "deviceio": "tmd", "recording": "trc", "search": "tse", "replay": "trp", "receiver": "trv"}
T = {}


def E(tag, value):
    return f"<{tag}>{{{value}}}</{tag}>"


def simple(service, names, summary=None):
    for n in names.split():
        T.setdefault(service, []).append((n, [], summary or words(n), f"<{PREFIX[service]}:{n}/>"))


def op(service, name, args, inner, summary=None):
    p = PREFIX[service]
    T.setdefault(service, []).append((name, args.split(), summary or words(name), f"<{p}:{name}>{inner}</{p}:{name}>"))


def words(n):
    return re.sub(r"(?<=[a-z0-9])(?=[A-Z])|(?<=[A-Z])(?=[A-Z][a-z])", " ", n).capitalize() + "."


def by(service, name, tag, arg="token"):
    op(service, name, arg, E(f"{PREFIX[service]}:{tag}", arg))


# ---------------------------------------------------------------- Device
simple("device", "GetServiceCapabilities GetCapabilities GetWsdlUrl GetHostname GetDNS GetNetworkInterfaces GetNetworkProtocols "
       "GetNetworkDefaultGateway GetDeviceInformation GetSystemDateAndTime GetScopes GetDiscoveryMode GetUsers GetNTP "
       "GetDynamicDNS GetZeroConfiguration GetIPAddressFilter GetRelayOutputs GetDot11Capabilities GetSystemBackup "
       "GetGeoLocation GetSNMPConfiguration GetAccessPolicy GetRemoteUser GetPasswordComplexityOptions "
       "GetPasswordComplexityConfiguration GetPasswordHistoryConfiguration GetAuthFailureWarningOptions "
       "GetAuthFailureWarningConfiguration GetStorageConfigurations GetSystemSupportInformation GetSystemUris GetEndpointReference")
op("device", "GetServices", "include", E("tds:IncludeCapability", "include"), "List services, addresses and versions.")
op("device", "SetHostname", "name", E("tds:Name", "name"))
op("device", "SetHostnameFromDHCP", "enabled", E("tds:FromDHCP", "enabled"))
op("device", "SetDNS", "from_dhcp extra", E("tds:FromDHCP", "from_dhcp") + "{!extra}")
op("device", "SetNTP", "from_dhcp extra", E("tds:FromDHCP", "from_dhcp") + "{!extra}")
op("device", "SetDynamicDNS", "kind", E("tds:Type", "kind"))
op("device", "SetNetworkInterfaces", "token interface", E("tds:InterfaceToken", "token") + "<tds:NetworkInterface>{!interface}</tds:NetworkInterface>")
op("device", "SetNetworkProtocols", "protocols", "{!protocols}")
op("device", "SetNetworkDefaultGateway", "addresses", "{!addresses}")
op("device", "SetZeroConfiguration", "token enabled", E("tds:InterfaceToken", "token") + E("tds:Enabled", "enabled"))
for n in ("SetIPAddressFilter", "AddIPAddressFilter", "RemoveIPAddressFilter"):
    op("device", n, "filter_type entries", "<tds:IPAddressFilter><tt:Type>{filter_type}</tt:Type>{!entries}</tds:IPAddressFilter>")
op("device", "SetSystemDateAndTime", "kind dst extra",
   E("tds:DateTimeType", "kind") + E("tds:DaylightSavings", "dst") + "{!extra}")
op("device", "SetSystemFactoryDefault", "kind", E("tds:FactoryDefault", "kind"), "DESTRUCTIVE: reset configuration ('Soft' or 'Hard').")
T["device"].append(("SystemReboot", [], "DISRUPTIVE: reboot the device.", "<tds:SystemReboot/>"))
for n in ("SetScopes", "AddScopes", "RemoveScopes"):
    tag = {"SetScopes": "tds:Scopes", "AddScopes": "tds:ScopeItem", "RemoveScopes": "tds:ScopeItem"}[n]
    op("device", n, "uris", "{!uris}", words(n)[:-1] + f"; uris is a string of <{tag}> elements.")
op("device", "SetDiscoveryMode", "mode", E("tds:DiscoveryMode", "mode"))
for n in ("CreateUsers", "SetUser"):
    op("device", n, "name password level", "<tds:User>" + E("tt:Username", "name") + E("tt:Password", "password") +
       E("tt:UserLevel", "level") + "</tds:User>")
op("device", "DeleteUsers", "name", E("tds:Username", "name"))
op("device", "SetRelayOutputSettings", "token properties", E("tds:RelayOutputToken", "token") + "<tds:Properties>{!properties}</tds:Properties>")
op("device", "SetRelayOutputState", "token state", E("tds:RelayOutputToken", "token") + E("tds:LogicalState", "state"))
op("device", "SendAuxiliaryCommand", "command", E("tds:AuxiliaryCommand", "command"))
by("device", "GetDot11Status", "InterfaceToken")
op("device", "GetSystemLog", "kind", E("tds:LogType", "kind"))
op("device", "SetGeoLocation", "location", "{!location}")
op("device", "DeleteGeoLocation", "location", "{!location}")
op("device", "SetSNMPConfiguration", "configuration", "{!configuration}")
op("device", "SetAccessPolicy", "policy", "<tds:PolicyFile>{!policy}</tds:PolicyFile>")
op("device", "SetRemoteUser", "remote", "{!remote}")
op("device", "SetPasswordComplexityConfiguration", "settings", "{!settings}")
op("device", "SetPasswordHistoryConfiguration", "enabled length", E("tds:Enabled", "enabled") + E("tds:Length", "length"))
op("device", "SetAuthFailureWarningConfiguration", "enabled period failures",
   E("tds:Enabled", "enabled") + E("tds:MonitorPeriod", "period") + E("tds:MaxAuthFailures", "failures"))
op("device", "CreateStorageConfiguration", "kind data", '<tds:StorageConfiguration type="{kind}">{!data}</tds:StorageConfiguration>')
op("device", "SetStorageConfiguration", "configuration", "{!configuration}")
by("device", "GetStorageConfiguration", "Token")
by("device", "DeleteStorageConfiguration", "Token")

# ---------------------------------------------------------------- Events
simple("events", "GetServiceCapabilities GetEventProperties GetEventBrokers")
op("events", "CreatePullPointSubscription", "filter_xml", "{!filter_xml}<tev:InitialTerminationTime>PT60S</tev:InitialTerminationTime>",
   "Create a pull point; filter_xml is '' or a <tev:Filter> element.")
op("events", "PullMessages", "limit", "<tev:Timeout>PT3S</tev:Timeout>" + E("tev:MessageLimit", "limit"))
simple("events", "SetSynchronizationPoint")
T["events"].append(("Unsubscribe", [], "Unsubscribe.", "<wsnt:Unsubscribe/>"))
op("events", "Seek", "utc", E("tev:UtcTime", "utc"))
op("events", "AddEventBroker", "address prefix", "<tev:EventBroker><tev:Address>{address}</tev:Address><tev:TopicPrefix>{prefix}</tev:TopicPrefix></tev:EventBroker>")
op("events", "DeleteEventBroker", "address", E("tev:Address", "address"))

# ---------------------------------------------------------------- Media ver10 (Profiles S, G)
simple("media", "GetServiceCapabilities GetProfiles GetVideoSources GetAudioSources")
by("media", "GetProfile", "ProfileToken")
by("media", "DeleteProfile", "ProfileToken")
op("media", "CreateProfile", "name", E("trt:Name", "name"))
for fam in ("VideoSource", "VideoEncoder", "AudioSource", "AudioEncoder", "Metadata"):
    cfg = f"{fam}Configuration"
    simple("media", f"Get{cfg}s")
    by("media", f"Get{cfg}", "ConfigurationToken")
    by("media", f"GetCompatible{cfg}s", "ProfileToken", "profile")
    op("media", f"Get{cfg}Options", "token profile", E("trt:ConfigurationToken", "token") + E("trt:ProfileToken", "profile"))
    op("media", f"Set{cfg}", "configuration", "{!configuration}<trt:ForcePersistence>true</trt:ForcePersistence>")
    op("media", f"Add{cfg}", "profile token", E("trt:ProfileToken", "profile") + E("trt:ConfigurationToken", "token"))
    by("media", f"Remove{cfg}", "ProfileToken", "profile")
by("media", "GetGuaranteedNumberOfVideoEncoderInstances", "ConfigurationToken")
op("media", "AddPTZConfiguration", "profile token", E("trt:ProfileToken", "profile") + E("trt:ConfigurationToken", "token"))
by("media", "RemovePTZConfiguration", "ProfileToken", "profile")
op("media", "GetStreamUri", "profile stream protocol",
   "<trt:StreamSetup><tt:Stream>{stream}</tt:Stream><tt:Transport><tt:Protocol>{protocol}</tt:Protocol></tt:Transport>"
   "</trt:StreamSetup><trt:ProfileToken>{profile}</trt:ProfileToken>")
for n in ("SetSynchronizationPoint", "StartMulticastStreaming", "StopMulticastStreaming"):
    by("media", n, "ProfileToken", "profile")

# ---------------------------------------------------------------- Media ver20 (Profiles T, M)
simple("media2", "GetServiceCapabilities")
op("media2", "GetProfiles", "types", "{!types}", "types is '' or a string of <tr2:Type> elements such as All.")
op("media2", "CreateProfile", "name", E("tr2:Name", "name"))
by("media2", "DeleteProfile", "Token")
for n in ("VideoSource", "VideoEncoder", "AudioSource", "AudioEncoder", "AudioOutput", "AudioDecoder", "Metadata", "Analytics"):
    simple("media2", f"Get{n}Configurations")
for n in ("VideoSource", "VideoEncoder", "AudioSource", "AudioEncoder", "AudioDecoder", "Metadata"):
    op("media2", f"Get{n}ConfigurationOptions", "token", E("tr2:ConfigurationToken", "token"))
for n in ("VideoSource", "VideoEncoder", "AudioEncoder", "Metadata"):
    op("media2", f"Set{n}Configuration", "configuration",
       "{!configuration}")
for n in ("AddConfiguration", "RemoveConfiguration"):
    op("media2", n, "profile kind token", E("tr2:ProfileToken", "profile") +
       "<tr2:Configuration><tr2:Type>{kind}</tr2:Type><tr2:Token>{token}</tr2:Token></tr2:Configuration>")
by("media2", "GetVideoEncoderInstances", "ConfigurationToken")
op("media2", "GetStreamUri", "profile protocol", E("tr2:Protocol", "protocol") + E("tr2:ProfileToken", "profile"))
for n in ("GetSnapshotUri", "SetSynchronizationPoint"):
    by("media2", n, "ProfileToken", "profile")
by("media2", "GetVideoSourceModes", "VideoSourceToken")
op("media2", "SetVideoSourceMode", "source mode", E("tr2:VideoSourceToken", "source") + E("tr2:VideoSourceModeToken", "mode"))
by("media2", "GetOSDs", "ConfigurationToken")
by("media2", "GetOSDOptions", "ConfigurationToken")
by("media2", "DeleteOSD", "OSDToken")
op("media2", "CreateOSD", "osd", "{!osd}", "Create a text on-screen display.")
T["media2"].append(("CreateOSDImage", ["osd"], "Create an image on-screen display (operation CreateOSD).", "<tr2:CreateOSD>{!osd}</tr2:CreateOSD>"))
op("media2", "SetOSD", "osd", "{!osd}")

# ---------------------------------------------------------------- PTZ
simple("ptz", "GetServiceCapabilities GetNodes GetConfigurations")
by("ptz", "GetNode", "NodeToken")
by("ptz", "GetConfiguration", "PTZConfigurationToken")
by("ptz", "GetConfigurationOptions", "ConfigurationToken")
by("ptz", "GetCompatibleConfigurations", "ProfileToken", "profile")
op("ptz", "SetConfiguration", "configuration", "{!configuration}<tptz:ForcePersistence>true</tptz:ForcePersistence>")
op("ptz", "GetStatus", "profile", E("tptz:ProfileToken", "profile"))
op("ptz", "ContinuousMove", "profile velocity", E("tptz:ProfileToken", "profile") + "<tptz:Velocity>{!velocity}</tptz:Velocity><tptz:Timeout>PT1S</tptz:Timeout>")
op("ptz", "Stop", "profile", E("tptz:ProfileToken", "profile") + "<tptz:PanTilt>true</tptz:PanTilt><tptz:Zoom>true</tptz:Zoom>")
op("ptz", "AbsoluteMove", "profile position", E("tptz:ProfileToken", "profile") + "<tptz:Position>{!position}</tptz:Position>")
op("ptz", "RelativeMove", "profile translation", E("tptz:ProfileToken", "profile") + "<tptz:Translation>{!translation}</tptz:Translation>")
by("ptz", "GetPresets", "ProfileToken", "profile")
op("ptz", "SetPreset", "profile name", E("tptz:ProfileToken", "profile") + E("tptz:PresetName", "name"))
for n in ("GotoPreset", "RemovePreset"):
    op("ptz", n, "profile preset", E("tptz:ProfileToken", "profile") + E("tptz:PresetToken", "preset"))
by("ptz", "GotoHomePosition", "ProfileToken", "profile")
by("ptz", "SetHomePosition", "ProfileToken", "profile")
op("ptz", "SendAuxiliaryCommand", "profile command", E("tptz:ProfileToken", "profile") + E("tptz:AuxiliaryData", "command"))

# ---------------------------------------------------------------- Imaging, Analytics, DeviceIO
simple("imaging", "GetServiceCapabilities")
for n in ("GetImagingSettings", "GetOptions", "GetMoveOptions", "GetStatus", "Stop"):
    by("imaging", n, "VideoSourceToken")
op("imaging", "SetImagingSettings", "token settings", E("timg:VideoSourceToken", "token") + "{!settings}")
op("imaging", "Move", "token focus", E("timg:VideoSourceToken", "token") + "<timg:Focus>{!focus}</timg:Focus>")

simple("analytics", "GetServiceCapabilities")
for n in ("GetSupportedRules", "GetRules", "GetSupportedAnalyticsModules", "GetAnalyticsModules"):
    by("analytics", n, "ConfigurationToken")
op("analytics", "GetSupportedMetadata", "", "", "Describe the metadata the device produces.")
for n, tag in (("GetRuleOptions", "Rule"), ("GetAnalyticsModuleOptions", "Module")):
    op("analytics", n, "token", E("tan:ConfigurationToken", "token"))
for n, tag in (("CreateRules", "Rule"), ("ModifyRules", "Rule"), ("CreateAnalyticsModules", "AnalyticsModule"), ("ModifyAnalyticsModules", "AnalyticsModule")):
    op("analytics", n, "token items", E("tan:ConfigurationToken", "token") + "{!items}", words(n)[:-1] + f"; items is a string of <tan:{tag}> elements.")
for n, tag in (("DeleteRules", "RuleName"), ("DeleteAnalyticsModules", "AnalyticsModuleName")):
    op("analytics", n, "token name", E("tan:ConfigurationToken", "token") + E(f"tan:{tag}", "name"))

simple("deviceio", "GetServiceCapabilities GetVideoSources GetAudioSources GetAudioOutputs GetDigitalInputs")
# deviceio.wsdl reuses the Device service elements (tds:) for these two operations
T["deviceio"].append(("GetRelayOutputs", [], "Get relay outputs.", "<tds:GetRelayOutputs/>"))
by("deviceio", "GetRelayOutputOptions", "RelayOutputToken")
by("deviceio", "GetDigitalInputConfigurationOptions", "Token")
op("deviceio", "SetRelayOutputSettings", "token properties", "<tmd:RelayOutput token=\"{token}\"><tt:Properties>{!properties}</tt:Properties></tmd:RelayOutput>")
T["deviceio"].append(("SetRelayOutputState", ["token", "state"], "Set relay output state.",
                      "<tds:SetRelayOutputState><tds:RelayOutputToken>{token}</tds:RelayOutputToken>"
                      "<tds:LogicalState>{state}</tds:LogicalState></tds:SetRelayOutputState>"))
op("deviceio", "SetDigitalInputConfigurations", "token idle", "<tmd:DigitalInputs token=\"{token}\" IdleState=\"{idle}\"/>")

# ---------------------------------------------------------------- Recording, Search, Replay, Receiver
simple("recording", "GetServiceCapabilities GetRecordings GetRecordingJobs")
op("recording", "CreateRecording", "configuration", "<trc:RecordingConfiguration>{!configuration}</trc:RecordingConfiguration>")
by("recording", "DeleteRecording", "RecordingToken")
op("recording", "CreateTrack", "recording configuration", E("trc:RecordingToken", "recording") + "<trc:TrackConfiguration>{!configuration}</trc:TrackConfiguration>")
op("recording", "DeleteTrack", "recording track", E("trc:RecordingToken", "recording") + E("trc:TrackToken", "track"))
by("recording", "GetRecordingConfiguration", "RecordingToken")
op("recording", "SetRecordingConfiguration", "recording configuration", E("trc:RecordingToken", "recording") + "{!configuration}")
op("recording", "GetTrackConfiguration", "recording track", E("trc:RecordingToken", "recording") + E("trc:TrackToken", "track"))
op("recording", "SetTrackConfiguration", "recording track configuration", E("trc:RecordingToken", "recording") + E("trc:TrackToken", "track") + "{!configuration}")
op("recording", "CreateRecordingJob", "configuration", "<trc:JobConfiguration>{!configuration}</trc:JobConfiguration>")
for n in ("DeleteRecordingJob", "GetRecordingJobConfiguration", "GetRecordingJobState"):
    by("recording", n, "JobToken")
op("recording", "SetRecordingJobConfiguration", "job configuration", E("trc:JobToken", "job") + "{!configuration}")
op("recording", "SetRecordingJobMode", "job mode", E("trc:JobToken", "job") + E("trc:Mode", "mode"))
by("recording", "GetRecordingOptions", "RecordingToken")

simple("search", "GetServiceCapabilities GetRecordingSummary")
by("search", "GetRecordingInformation", "RecordingToken")
op("search", "GetMediaAttributes", "recording time", E("tse:RecordingTokens", "recording") + E("tse:Time", "time"))
op("search", "FindRecordings", "xpath", "<tse:Scope>{!xpath}</tse:Scope><tse:KeepAliveTime>PT30S</tse:KeepAliveTime>",
   "Start a recording search; xpath is '' or a <tt:RecordingInformationFilter> element.")
op("search", "FindEvents", "start", E("tse:StartPoint", "start") + "<tse:Scope/><tse:SearchFilter/>"
   "<tse:IncludeStartState>false</tse:IncludeStartState><tse:KeepAliveTime>PT30S</tse:KeepAliveTime>")
for n in ("GetRecordingSearchResults", "GetEventSearchResults"):
    op("search", n, "token", E("tse:SearchToken", "token") + "<tse:WaitTime>PT3S</tse:WaitTime>")
by("search", "EndSearch", "SearchToken")

simple("replay", "GetServiceCapabilities GetReplayConfiguration")
op("replay", "GetReplayUri", "recording", "<trp:StreamSetup><tt:Stream>RTP-Unicast</tt:Stream><tt:Transport><tt:Protocol>RTSP</tt:Protocol>"
   "</tt:Transport></trp:StreamSetup><trp:RecordingToken>{recording}</trp:RecordingToken>")
op("replay", "SetReplayConfiguration", "timeout", "<trp:Configuration><tt:SessionTimeout>{timeout}</tt:SessionTimeout></trp:Configuration>")

simple("receiver", "GetServiceCapabilities GetReceivers")
by("receiver", "GetReceiver", "ReceiverToken")
by("receiver", "DeleteReceiver", "ReceiverToken")
by("receiver", "GetReceiverState", "ReceiverToken")
op("receiver", "CreateReceiver", "configuration", "<trv:Configuration>{!configuration}</trv:Configuration>")
op("receiver", "ConfigureReceiver", "token configuration", E("trv:ReceiverToken", "token") + "<trv:Configuration>{!configuration}</trv:Configuration>")
op("receiver", "SetReceiverMode", "token mode", E("trv:ReceiverToken", "token") + E("trv:Mode", "mode"))


def levels(check):
    found = {}
    for p in PROFILES:
        for r in rows(p):
            if r["check"] == check:
                cond = f" if '{r['feature']}'" if r["section_level"] == "C" else ""
                cond += f" if '{r['needs']}'" if r["needs"] else ""
                name = {"M": "Mandatory", "C": "Conditional", "O": "Optional"}
                level = "Conditional" if cond and r["level"] == "M" else name[r["level"]]
                label = "Core" if p == "Core" else f"Profile {p} §{r['section']}"
                found[p] = f"{label}: {level}{cond}"
    return list(found.values()) or ["Not listed by Core or Profiles S/G/T/M: Optional"]


def main():
    out = ROOT / "onvif" / "services"
    out.mkdir(exist_ok=True)
    for service, ops in T.items():
        code = [f'"""ONVIF {service} service. GENERATED by tools/generate.py: edit that file, not this one."""',
                "from ..soap import x", ""]
        for name, args, summary, body in ops:
            doc = "\n".join(f"    {l}" for l in levels(f"{service}.{name}"))
            if re.search(r"\{!?\w+\}", body):
                expr = re.sub(r"\{(!?)(\w+)\}", lambda m: "{%s}" % (m[2] if m[1] else f"x({m[2]})"), body)
                expr = "f" + repr(expr)
            else:
                expr = repr(body)
            sig = ", ".join(["c"] + args)
            code += ["", f"def {name}({sig}, **kw):", f'    """{summary}', "", doc, '    """',
                     f'    return c.call("{service}", {expr}, **kw)', ""]
        (out / f"{service}.py").write_text("\n".join(code))
    (out / "__init__.py").write_text("from . import " + ", ".join(T) + "\n")
    have = {f"{s}.{o[0]}" for s, ops in T.items() for o in ops}
    special = {"events.Notify", "events.Subscribe", "events.Renew", "events.TopicFilter", "events.MessageContentFilter",
               "events.MQTTPublish", "search.XPathDialect"}
    listed = {r["check"] for p in PROFILES for r in rows(p) if r["check"].split(".")[0] in PREFIX}
    print(f"{len(have)} functions; listed operations without a function: {sorted(listed - have - special)}")


if __name__ == "__main__":
    main()
