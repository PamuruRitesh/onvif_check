"""The test cases. Each check id from profiles.py maps to a function here.

allow levels (nothing below is run unless asked for with --allow):
  write          reversible configuration changes, temporary users/profiles
  move           PTZ and focus motors move
  disruptive     network settings, relay outputs, home position, reboot
  factory-reset  SetSystemFactoryDefault (soft)
Read-only checks always run.
"""
import contextlib, datetime, secrets
from urllib.parse import urlsplit

from . import notify
from .rtsp import Rtsp
from .soap import SoapFault, find, findall, retag, stamp, text, x
from .services import (analytics, device, deviceio, events, imaging, media, media2, ptz, receiver, recording, replay, search)

CHECKS = {}
MODULES = {m.__name__.split(".")[-1]: m for m in
           (analytics, device, deviceio, events, imaging, media, media2, ptz, receiver, recording, replay, search)}


class Skip(Exception):
    """The check could not be run; the requirement stays unverified."""


def check(*ids, allow=None):
    def register(fn):
        for i in ids:
            CHECKS[i] = (fn, allow, ids)
        return fn
    return register


def ok(response, op):
    """A SOAP call passes when the device answers with <OpResponse>."""
    name = response.tag.split("}")[-1]
    assert name == op + "Response", f"unexpected reply <{name}>"
    return response


def step(ctx, check_id, fn):
    """Record one operation of a multi-step scenario without aborting the others."""
    try:
        detail = fn()
        ctx.results[check_id] = ("PASS", detail if isinstance(detail, str) else "")
    except Skip as e:
        ctx.results[check_id] = ("SKIP", str(e))
    except LookupError as e:
        ctx.results[check_id] = ("SKIP", str(e))
    except Exception as e:
        ctx.results[check_id] = ("FAIL", f"{type(e).__name__}: {e}")


def do(ctx, module, op, *args):
    ok(getattr(module, op)(ctx.c, *args), op)


def child(response, index=0):
    if len(response) <= index:
        raise LookupError("the device returned nothing to write back")
    return response[index]


# =================================================================== reads ===
def read(service, op, *providers):
    """Register a read-only check; providers build the arguments from the context."""
    @check(f"{service}.{op}")
    def run(ctx):
        module = MODULES[service]
        args = [p(ctx) if callable(p) else p for p in providers]
        r = ok(ctx.call(module, op, *args), op)
        return f"{len(r)} element(s)"


for s, names in {
    "device": "GetServiceCapabilities GetCapabilities GetWsdlUrl GetHostname GetDNS GetNetworkInterfaces GetNetworkProtocols "
              "GetNetworkDefaultGateway GetDeviceInformation GetSystemDateAndTime GetScopes GetDiscoveryMode GetUsers GetNTP "
              "GetDynamicDNS GetZeroConfiguration GetIPAddressFilter GetRelayOutputs GetDot11Capabilities GetSystemBackup "
              "GetGeoLocation GetSNMPConfiguration GetAccessPolicy GetRemoteUser GetPasswordComplexityOptions "
              "GetPasswordComplexityConfiguration GetPasswordHistoryConfiguration GetAuthFailureWarningOptions "
              "GetAuthFailureWarningConfiguration GetStorageConfigurations GetSystemSupportInformation GetSystemUris GetEndpointReference",
    "events": "GetServiceCapabilities GetEventProperties GetEventBrokers",
    "media": "GetServiceCapabilities GetProfiles GetVideoSources GetAudioSources GetVideoSourceConfigurations "
             "GetVideoEncoderConfigurations GetAudioSourceConfigurations GetAudioEncoderConfigurations GetMetadataConfigurations",
    "media2": "GetServiceCapabilities GetVideoSourceConfigurations GetVideoEncoderConfigurations GetAudioSourceConfigurations "
              "GetAudioEncoderConfigurations GetAudioOutputConfigurations GetAudioDecoderConfigurations "
              "GetMetadataConfigurations GetAnalyticsConfigurations",
    "ptz": "GetServiceCapabilities GetNodes GetConfigurations", "imaging": "GetServiceCapabilities",
    "analytics": "GetServiceCapabilities GetSupportedMetadata",
    "deviceio": "GetServiceCapabilities GetVideoSources GetAudioSources GetAudioOutputs GetRelayOutputs GetDigitalInputs",
    "recording": "GetServiceCapabilities GetRecordings GetRecordingJobs",
    "search": "GetServiceCapabilities GetRecordingSummary", "replay": "GetServiceCapabilities GetReplayConfiguration",
    "receiver": "GetServiceCapabilities GetReceivers",
}.items():
    for n in names.split():
        read(s, n)

read("device", "GetServices", False)
read("device", "GetSystemLog", "System")
read("device", "GetDot11Status", lambda c: child(c.call(device, "GetNetworkInterfaces")).get("token"))
read("device", "GetStorageConfiguration", lambda c: c.first(device, "GetStorageConfigurations", "storage configuration"))
read("media", "GetProfile", lambda c: c.profile())
read("media2", "GetProfiles", "<tr2:Type>All</tr2:Type>")
for fam in ("VideoSource", "VideoEncoder", "AudioSource", "AudioEncoder", "Metadata"):
    cfg = lambda c, f=fam: c.first(media, f"Get{f}Configurations", f"{f} configuration")
    read("media", f"Get{fam}Configuration", cfg)
    read("media", f"GetCompatible{fam}Configurations", lambda c: c.profile())
    read("media", f"Get{fam}ConfigurationOptions", cfg, lambda c: c.profile())
read("media", "GetGuaranteedNumberOfVideoEncoderInstances",
     lambda c: c.first(media, "GetVideoSourceConfigurations", "video source configuration"))
for fam in ("VideoSource", "VideoEncoder", "AudioSource", "AudioEncoder", "AudioDecoder", "Metadata"):
    read("media2", f"Get{fam}ConfigurationOptions", lambda c, f=fam: c.first(media2, f"Get{f}Configurations", f"{f} configuration"))
read("media2", "GetVideoEncoderInstances", lambda c: c.first(media2, "GetVideoSourceConfigurations", "video source configuration"))
read("media2", "GetVideoSourceModes", lambda c: c.video_source())
read("media2", "GetOSDs", "")
read("media2", "GetOSDOptions", lambda c: c.first(media2, "GetVideoSourceConfigurations", "video source configuration"))
read("ptz", "GetNode", lambda c: c.first(ptz, "GetNodes", "PTZ node"))
read("ptz", "GetConfiguration", lambda c: c.first(ptz, "GetConfigurations", "PTZ configuration"))
read("ptz", "GetConfigurationOptions", lambda c: c.first(ptz, "GetConfigurations", "PTZ configuration"))
read("ptz", "GetCompatibleConfigurations", lambda c: c.ptz_profile())
read("ptz", "GetStatus", lambda c: c.ptz_profile())
read("ptz", "GetPresets", lambda c: c.ptz_profile())
for n in ("GetImagingSettings", "GetOptions", "GetMoveOptions", "GetStatus"):
    read("imaging", n, lambda c: c.video_source())


def analytics_token(ctx):
    if "media2" in ctx.c.services:
        return ctx.first(media2, "GetAnalyticsConfigurations", "analytics configuration")
    raise LookupError("no analytics configuration")


for n in ("GetSupportedRules", "GetRules", "GetRuleOptions", "GetSupportedAnalyticsModules", "GetAnalyticsModules",
          "GetAnalyticsModuleOptions"):
    read("analytics", n, analytics_token)
read("deviceio", "GetRelayOutputOptions", lambda c: child(c.call(deviceio, "GetRelayOutputs")).get("token"))
read("deviceio", "GetDigitalInputConfigurationOptions", lambda c: child(c.call(deviceio, "GetDigitalInputs")).get("token"))
recording_token = lambda c: text(child(c.call(recording, "GetRecordings")), "tt:RecordingToken") if len(c.call(recording, "GetRecordings")) else c.first(recording, "GetRecordings", "recording")
job_token = lambda c: text(child(c.call(recording, "GetRecordingJobs")), "tt:JobToken")


def track_token(ctx):
    token = text(ctx.call(recording, "GetRecordings"), ".//tt:TrackToken")
    if not token:
        raise LookupError("no track on the device")
    return token


read("recording", "GetRecordingConfiguration", recording_token)
read("recording", "GetRecordingOptions", recording_token)
read("recording", "GetTrackConfiguration", recording_token, track_token)
read("recording", "GetRecordingJobConfiguration", job_token)
read("recording", "GetRecordingJobState", job_token)
read("search", "GetRecordingInformation", recording_token)
read("search", "GetMediaAttributes", recording_token, lambda c: now())
read("replay", "GetReplayUri", recording_token)
read("receiver", "GetReceiver", lambda c: c.first(receiver, "GetReceivers", "receiver"))
read("receiver", "GetReceiverState", lambda c: c.first(receiver, "GetReceivers", "receiver"))


def now(offset_days=0):
    return (datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(days=offset_days)).strftime("%Y-%m-%dT%H:%M:%SZ")


# ================================================= authentication, discovery ===
def auth_check(ctx, mode):
    ok(device.GetUsers(ctx.c, auth=mode), "GetUsers")
    try:
        device.GetUsers(ctx.c, auth="none")
    except SoapFault:
        return "accepted with credentials, rejected without"
    raise AssertionError("device answered GetUsers with no credentials at all")


check("auth.digest")(lambda ctx: auth_check(ctx, "digest"))
check("auth.wsse")(lambda ctx: auth_check(ctx, "wsse"))


@check("discovery.probe")
def discovery_probe(ctx):
    from .discovery import probe
    found = probe(ctx.c.host)
    ctx.c.log.append({"time": stamp(), "proto": "WS-Discovery over UDP", "url": f"udp://{ctx.c.host}:3702",
                      "status": "-", "request": "Probe for dn:NetworkVideoTransmitter", "response": str(found or "no ProbeMatch")})
    if not found:
        raise AssertionError("no ProbeMatch from the device (check UDP 3702 is reachable)")
    return ", ".join(found[0]["xaddrs"])


SCOPES = {"S": "Streaming", "G": "G", "T": "T", "M": "M"}
for letter, name in SCOPES.items():
    def scope(ctx, name=name):
        want = f"onvif://www.onvif.org/Profile/{name}"
        assert any(s.rstrip("/") == want for s in ctx.scopes()), f"scope {want} is missing"
    check(f"scope.{letter}")(scope)


# ============================================================ safe write-back ===
def writer(check_id, allow, fn):
    check(check_id, allow=allow)(fn)


def echo(module, get_op, set_op, build, *get_args):
    """Set-op that writes back exactly what the matching Get returned."""
    return lambda ctx: do(ctx, module, set_op, *build(ctx, getattr(module, get_op)(ctx.c, *[a(ctx) if callable(a) else a for a in get_args])))


def inner(element, prefix):
    """Children of an element, moved into the request namespace."""
    return "".join(retag(e, f"{prefix}:{e.tag.split('}')[1]}") for e in element)


writer("device.SetHostname", "write", echo(device, "GetHostname", "SetHostname", lambda c, r: [text(r, ".//tt:Name")]))
writer("device.SetHostnameFromDHCP", "disruptive", echo(device, "GetHostname", "SetHostnameFromDHCP",
       lambda c, r: [text(r, ".//tt:FromDHCP") == "true"]))


def dns_like(ctx, response, manual):
    info = child(response)
    from_dhcp = text(info, "tt:FromDHCP") == "true"
    extra = "" if from_dhcp else "".join(retag(e, f"tds:{e.tag.split('}')[1]}") for e in info
                                         if e.tag.split("}")[1] in (manual, "SearchDomain"))
    return [from_dhcp, extra]


writer("device.SetDNS", "write", echo(device, "GetDNS", "SetDNS", lambda c, r: dns_like(c, r, "DNSManual")))
writer("device.SetNTP", "write", echo(device, "GetNTP", "SetNTP", lambda c, r: dns_like(c, r, "NTPManual")))
writer("device.SetDynamicDNS", "write", echo(device, "GetDynamicDNS", "SetDynamicDNS", lambda c, r: [text(r, ".//tt:Type", "NoUpdate")]))


def set_interfaces(ctx):
    nic = child(device.GetNetworkInterfaces(ctx.c))
    enabled = text(nic, "tt:Enabled", "true")
    do(ctx, device, "SetNetworkInterfaces", nic.get("token"), f"<tt:Enabled>{enabled}</tt:Enabled>")


writer("device.SetNetworkInterfaces", "disruptive", set_interfaces)
writer("device.SetNetworkProtocols", "disruptive", echo(device, "GetNetworkProtocols", "SetNetworkProtocols",
       lambda c, r: [inner(r, "tds")]))


def gateway(ctx, r):
    info = child(r)
    if not len(info):
        raise LookupError("no default gateway configured")
    return [inner(info, "tds")]


writer("device.SetNetworkDefaultGateway", "disruptive",
       echo(device, "GetNetworkDefaultGateway", "SetNetworkDefaultGateway", gateway))
writer("device.SetZeroConfiguration", "disruptive", echo(device, "GetZeroConfiguration", "SetZeroConfiguration",
       lambda c, r: [text(r, ".//tt:InterfaceToken"), text(r, ".//tt:Enabled") == "true"]))


def set_time(ctx):
    r = device.GetSystemDateAndTime(ctx.c)
    kind = text(r, ".//tt:DateTimeType", "Manual")
    dst = text(r, ".//tt:DaylightSavings", "false") == "true"
    extra = ""
    zone = text(r, ".//tt:TimeZone/tt:TZ")
    if zone:
        extra += f"<tds:TimeZone><tt:TZ>{x(zone)}</tt:TZ></tds:TimeZone>"
    if kind == "Manual":
        t = datetime.datetime.now(datetime.timezone.utc) + ctx.c.clock_offset
        extra += (f"<tds:UTCDateTime><tt:Time><tt:Hour>{t.hour}</tt:Hour><tt:Minute>{t.minute}</tt:Minute><tt:Second>{t.second}</tt:Second></tt:Time>"
                  f"<tt:Date><tt:Year>{t.year}</tt:Year><tt:Month>{t.month}</tt:Month><tt:Day>{t.day}</tt:Day></tt:Date></tds:UTCDateTime>")
    do(ctx, device, "SetSystemDateAndTime", kind, dst, extra)


writer("device.SetSystemDateAndTime", "write", set_time)
writer("device.SetDiscoveryMode", "write", echo(device, "GetDiscoveryMode", "SetDiscoveryMode",
       lambda c, r: [text(r, "tds:DiscoveryMode", "Discoverable")]))


def set_scopes(ctx):
    mine = [text(s, "tt:ScopeItem") for s in device.GetScopes(ctx.c) if text(s, "tt:ScopeDef") == "Configurable"]
    if not mine:
        raise LookupError("no configurable scopes to write back")
    do(ctx, device, "SetScopes", "".join(f"<tds:Scopes>{x(s)}</tds:Scopes>" for s in mine))


writer("device.SetScopes", "write", set_scopes)


@check("device.AddScopes", "device.RemoveScopes", allow="write")
def add_remove_scope(ctx):
    item = f"<tds:ScopeItem>onvif://www.onvif.org/name/tester{secrets.token_hex(3)}</tds:ScopeItem>"
    step(ctx, "device.AddScopes", lambda: do(ctx, device, "AddScopes", item))
    step(ctx, "device.RemoveScopes", lambda: do(ctx, device, "RemoveScopes", item))


@check("device.CreateUsers", "device.SetUser", "device.DeleteUsers", allow="write")
def users(ctx):
    name = "onvif_t_" + secrets.token_hex(3)
    password = lambda: "Aa1!" + secrets.token_urlsafe(9)
    step(ctx, "device.CreateUsers", lambda: do(ctx, device, "CreateUsers", name, password(), "User"))
    if ctx.results["device.CreateUsers"][0] != "PASS":
        for i in ("device.SetUser", "device.DeleteUsers"):
            ctx.results[i] = ("SKIP", "CreateUsers failed, so there is no temporary user to use")
        return
    try:
        step(ctx, "device.SetUser", lambda: do(ctx, device, "SetUser", name, password(), "User"))
    finally:
        step(ctx, "device.DeleteUsers", lambda: do(ctx, device, "DeleteUsers", name))


writer("device.SetRelayOutputSettings", "disruptive", echo(device, "GetRelayOutputs", "SetRelayOutputSettings",
       lambda c, r: [child(r).get("token"), inner(find(child(r), "tt:Properties"), "tt")]))
writer("device.SetRelayOutputState", "disruptive",
       lambda ctx: do(ctx, device, "SetRelayOutputState", child(ctx.call(device, "GetRelayOutputs")).get("token"), "inactive"))


def aux(ctx):
    command = (ctx.cap(device, "AuxiliaryCommands") or "").split()
    if not command:
        raise LookupError("device lists no auxiliary commands")
    safe = next((c for c in command if c.endswith("|Off")), None)
    if not safe:
        raise Skip("no '|Off' command to send safely")
    do(ctx, device, "SendAuxiliaryCommand", safe)


writer("device.SendAuxiliaryCommand", "disruptive", aux)
writer("device.SystemReboot", "disruptive", lambda ctx: do(ctx, device, "SystemReboot"))
writer("device.SetSystemFactoryDefault", "factory-reset", lambda ctx: do(ctx, device, "SetSystemFactoryDefault", "Soft"))


# ===================================================================== media ===
for fam in ("VideoSource", "VideoEncoder", "AudioSource", "AudioEncoder", "Metadata"):
    writer(f"media.Set{fam}Configuration", "write", echo(media, f"Get{fam}Configurations", f"Set{fam}Configuration",
           lambda c, r: [retag(child(r), "trt:Configuration")]))
for fam in ("VideoSource", "VideoEncoder", "AudioEncoder", "Metadata"):
    writer(f"media2.Set{fam}Configuration", "write", echo(media2, f"Get{fam}Configurations", f"Set{fam}Configuration",
           lambda c, r: [retag(child(r), "tr2:Configuration")]))
writer("ptz.SetConfiguration", "write", echo(ptz, "GetConfigurations", "SetConfiguration",
       lambda c, r: [retag(child(r), "tptz:PTZConfiguration")]))
writer("imaging.SetImagingSettings", "write", lambda ctx: do(ctx, imaging, "SetImagingSettings", ctx.video_source(),
       retag(child(imaging.GetImagingSettings(ctx.c, ctx.video_source())), "timg:ImagingSettings")))

_FAMILIES = ("VideoSource", "VideoEncoder", "AudioSource", "AudioEncoder", "Metadata")


@check("media.CreateProfile", "media.DeleteProfile", "media.AddPTZConfiguration", "media.RemovePTZConfiguration",
       *[f"media.{v}{f}Configuration" for f in _FAMILIES for v in ("Add", "Remove")], allow="write")
def media_profile_cycle(ctx):
    """Temporary profile: create, add and remove every configuration family, delete."""
    made = {}

    def create():
        r = ok(media.CreateProfile(ctx.c, "onvif_t_" + secrets.token_hex(3)), "CreateProfile")
        made["token"] = child(r).get("token")
    step(ctx, "media.CreateProfile", create)
    token = made.get("token")
    if not token:
        for i in CHECKS["media.CreateProfile"][2][1:]:
            ctx.results[i] = ("SKIP", "CreateProfile failed")
        return
    try:
        for fam in _FAMILIES + ("PTZ",):
            family = ptz if fam == "PTZ" else media
            get = "GetConfigurations" if fam == "PTZ" else f"Get{fam}Configurations"
            step(ctx, f"media.Add{fam}Configuration", lambda: do(ctx, media, f"Add{fam}Configuration", token,
                 ctx.first(family, get, f"{fam} configuration")))
        for fam in ("PTZ",) + _FAMILIES[::-1]:
            if ctx.results[f"media.Add{fam}Configuration"][0] == "PASS":
                step(ctx, f"media.Remove{fam}Configuration", lambda: do(ctx, media, f"Remove{fam}Configuration", token))
            else:
                ctx.results[f"media.Remove{fam}Configuration"] = ("SKIP", "nothing was added")
    finally:
        step(ctx, "media.DeleteProfile", lambda: do(ctx, media, "DeleteProfile", token))


@check("media2.CreateProfile", "media2.DeleteProfile", "media2.AddConfiguration", "media2.RemoveConfiguration", allow="write")
def media2_profile_cycle(ctx):
    made = {}
    step(ctx, "media2.CreateProfile", lambda: made.update(
        token=text(ok(media2.CreateProfile(ctx.c, "onvif_t_" + secrets.token_hex(3)), "CreateProfile"), "tr2:Token")))
    if not made.get("token"):
        for i in ("media2.DeleteProfile", "media2.AddConfiguration", "media2.RemoveConfiguration"):
            ctx.results[i] = ("SKIP", "CreateProfile failed")
        return
    try:
        source = lambda: ctx.first(media2, "GetVideoSourceConfigurations", "video source configuration")
        step(ctx, "media2.AddConfiguration", lambda: do(ctx, media2, "AddConfiguration", made["token"], "VideoSource", source()))
        step(ctx, "media2.RemoveConfiguration", lambda: do(ctx, media2, "RemoveConfiguration", made["token"], "VideoSource", source()))
    finally:
        step(ctx, "media2.DeleteProfile", lambda: do(ctx, media2, "DeleteProfile", made["token"]))


writer("media.SetSynchronizationPoint", "write", lambda ctx: do(ctx, media, "SetSynchronizationPoint", ctx.profile()))
writer("media2.SetSynchronizationPoint", "write", lambda ctx: do(ctx, media2, "SetSynchronizationPoint", ctx.profile2()))


@check("media.StartMulticastStreaming", "media.StopMulticastStreaming", allow="write")
def multicast_control(ctx):
    step(ctx, "media.StartMulticastStreaming", lambda: do(ctx, media, "StartMulticastStreaming", ctx.profile()))
    step(ctx, "media.StopMulticastStreaming", lambda: do(ctx, media, "StopMulticastStreaming", ctx.profile()))


@check("media2.GetSnapshotUri")
def snapshot(ctx):
    uri = text(ok(media2.GetSnapshotUri(ctx.c, ctx.profile2()), "GetSnapshotUri"), "tr2:Uri")
    from requests.auth import HTTPDigestAuth
    r = ctx.c.session.get(ctx.rewrite(uri), auth=HTTPDigestAuth(ctx.c.user, ctx.c.password), timeout=ctx.c.timeout,
                          allow_redirects=False)
    assert r.status_code == 200 and r.content[:2] == b"\xff\xd8", f"snapshot URI did not return a JPEG (HTTP {r.status_code})"
    return f"{len(r.content)} byte JPEG"


@check("media2.CreateOSD", "media2.SetOSD", "media2.DeleteOSD", "media2.CreateOSDImage", allow="write")
def osd(ctx):
    made = {}

    def body(token, label):
        source = ctx.first(media2, "GetVideoSourceConfigurations", "video source configuration")
        return (f'<tr2:OSD token="{x(token)}"><tt:VideoSourceConfigurationToken>{x(source)}</tt:VideoSourceConfigurationToken>'
                "<tt:Type>Text</tt:Type><tt:Position><tt:Type>UpperLeft</tt:Type></tt:Position>"
                f"<tt:TextString><tt:Type>Plain</tt:Type><tt:PlainText>{label}</tt:PlainText></tt:TextString></tr2:OSD>")

    def create():
        made["token"] = text(ok(media2.CreateOSD(ctx.c, body("", "onvif test")), "CreateOSD"), "tr2:OSDToken")
    step(ctx, "media2.CreateOSD", create)
    ctx.results["media2.CreateOSDImage"] = ("SKIP", "needs an image already stored on the device; test by hand")
    if not made.get("token"):
        ctx.results["media2.SetOSD"] = ctx.results["media2.DeleteOSD"] = ("SKIP", "no temporary OSD was created")
        return
    try:
        step(ctx, "media2.SetOSD", lambda: do(ctx, media2, "SetOSD", body(made["token"], "onvif test 2")))
    finally:
        step(ctx, "media2.DeleteOSD", lambda: do(ctx, media2, "DeleteOSD", made["token"]))


writer("media2.SetVideoSourceMode", "disruptive", lambda ctx: do(ctx, media2, "SetVideoSourceMode", ctx.video_source(),
       next((m.get("token") for m in media2.GetVideoSourceModes(ctx.c, ctx.video_source()) if m.get("Enabled") == "true"), "")))


# =========================================================== PTZ and imaging ===
ZERO = '<tt:PanTilt x="0" y="0"/><tt:Zoom x="0"/>'
writer("ptz.ContinuousMove", "move", lambda ctx: do(ctx, ptz, "ContinuousMove", ctx.ptz_profile(), '<tt:PanTilt x="0.1" y="0"/>'))
writer("ptz.Stop", "move", lambda ctx: do(ctx, ptz, "Stop", ctx.ptz_profile()))
writer("ptz.RelativeMove", "move", lambda ctx: do(ctx, ptz, "RelativeMove", ctx.ptz_profile(), ZERO))


def absolute(ctx):
    profile = ctx.ptz_profile()
    position = find(ptz.GetStatus(ctx.c, profile), ".//tt:Position")
    if position is None:
        raise LookupError("GetStatus reports no position")
    do(ctx, ptz, "AbsoluteMove", profile, "".join(retag(e, f"tt:{e.tag.split('}')[1]}") for e in position))


writer("ptz.AbsoluteMove", "move", absolute)
writer("ptz.GotoHomePosition", "move", lambda ctx: do(ctx, ptz, "GotoHomePosition", ctx.ptz_profile()))
writer("ptz.SetHomePosition", "disruptive", lambda ctx: do(ctx, ptz, "SetHomePosition", ctx.ptz_profile()))


@check("ptz.SetPreset", "ptz.GotoPreset", "ptz.RemovePreset", allow="move")
def presets(ctx):
    made = {}
    step(ctx, "ptz.SetPreset", lambda: made.update(
        token=text(ok(ptz.SetPreset(ctx.c, ctx.ptz_profile(), "onvif_t"), "SetPreset"), "tptz:PresetToken")))
    if not made.get("token"):
        ctx.results["ptz.GotoPreset"] = ctx.results["ptz.RemovePreset"] = ("SKIP", "SetPreset failed")
        return
    step(ctx, "ptz.GotoPreset", lambda: do(ctx, ptz, "GotoPreset", ctx.ptz_profile(), made["token"]))
    step(ctx, "ptz.RemovePreset", lambda: do(ctx, ptz, "RemovePreset", ctx.ptz_profile(), made["token"]))


writer("ptz.SendAuxiliaryCommand", "disruptive",
       lambda ctx: do(ctx, ptz, "SendAuxiliaryCommand", ctx.ptz_profile(), "tt:Wiper|Off"))
writer("imaging.Move", "move", lambda ctx: do(ctx, imaging, "Move", ctx.video_source(),
       "<tt:Continuous><tt:Speed>0.1</tt:Speed></tt:Continuous>"))
writer("imaging.Stop", "move", lambda ctx: do(ctx, imaging, "Stop", ctx.video_source()))


# ================================================================= device IO ===
writer("deviceio.SetRelayOutputSettings", "disruptive", echo(deviceio, "GetRelayOutputs", "SetRelayOutputSettings",
       lambda c, r: [child(r).get("token"), inner(find(child(r), "tt:Properties"), "tt")]))
writer("deviceio.SetRelayOutputState", "disruptive", lambda ctx: do(ctx, deviceio, "SetRelayOutputState",
       child(ctx.call(deviceio, "GetRelayOutputs")).get("token"), "inactive"))
writer("deviceio.SetDigitalInputConfigurations", "disruptive", echo(deviceio, "GetDigitalInputs", "SetDigitalInputConfigurations",
       lambda c, r: [child(r).get("token"), child(r).get("IdleState", "open")]))


# ================================================================= analytics ===
def clone_cycle(ctx, kind, get_op, create_op, modify_op, delete_op, name_tag):
    """Copy an existing rule/module under a new name, modify it, delete it."""
    ids = [f"analytics.{o}" for o in (create_op, modify_op, delete_op)]
    name = "onvif_t_" + secrets.token_hex(3)
    try:
        token = analytics_token(ctx)
        source = child(getattr(analytics, get_op)(ctx.c, token))
        source.set("Name", name)
        item = retag(source, f"tan:{kind}")
    except Exception as e:
        for i in ids:
            ctx.results[i] = ("SKIP", f"no existing {kind} to copy: {e}")
        return
    step(ctx, ids[0], lambda: do(ctx, analytics, create_op, token, item))
    if ctx.results[ids[0]][0] != "PASS":
        ctx.results[ids[1]] = ctx.results[ids[2]] = ("SKIP", "create failed")
        return
    try:
        step(ctx, ids[1], lambda: do(ctx, analytics, modify_op, token, item))
    finally:
        step(ctx, ids[2], lambda: do(ctx, analytics, delete_op, token, name))


check("analytics.CreateRules", "analytics.ModifyRules", "analytics.DeleteRules", allow="write")(
    lambda ctx: clone_cycle(ctx, "Rule", "GetRules", "CreateRules", "ModifyRules", "DeleteRules", "RuleName"))
check("analytics.CreateAnalyticsModules", "analytics.ModifyAnalyticsModules", "analytics.DeleteAnalyticsModules", allow="write")(
    lambda ctx: clone_cycle(ctx, "AnalyticsModule", "GetAnalyticsModules", "CreateAnalyticsModules",
                            "ModifyAnalyticsModules", "DeleteAnalyticsModules", "AnalyticsModuleName"))


# ============================================== recording, search, receiver ===
@check("recording.CreateRecording", "recording.DeleteRecording", "recording.CreateTrack", "recording.DeleteTrack", allow="write")
def recording_cycle(ctx):
    made = {}
    config = ("<tt:Source><tt:SourceId>urn:onvif:tester</tt:SourceId><tt:Name>onvif_t</tt:Name><tt:Location>test</tt:Location>"
              "<tt:Description>test</tt:Description><tt:Address>urn:onvif:tester</tt:Address></tt:Source>"
              "<tt:Content>test</tt:Content><tt:MaximumRetentionTime>PT0S</tt:MaximumRetentionTime>")
    step(ctx, "recording.CreateRecording", lambda: made.update(
        rec=text(ok(recording.CreateRecording(ctx.c, config), "CreateRecording"), "trc:RecordingToken")))
    if not made.get("rec"):
        for i in ("recording.DeleteRecording", "recording.CreateTrack", "recording.DeleteTrack"):
            ctx.results[i] = ("SKIP", "CreateRecording failed or is not supported")
        return
    try:
        step(ctx, "recording.CreateTrack", lambda: made.update(track=text(ok(recording.CreateTrack(
            ctx.c, made["rec"], "<tt:TrackType>Video</tt:TrackType><tt:Description>t</tt:Description>"), "CreateTrack"), "trc:TrackToken")))
        if made.get("track"):
            step(ctx, "recording.DeleteTrack", lambda: do(ctx, recording, "DeleteTrack", made["rec"], made["track"]))
        else:
            ctx.results["recording.DeleteTrack"] = ("SKIP", "no temporary track")
    finally:
        step(ctx, "recording.DeleteRecording", lambda: do(ctx, recording, "DeleteRecording", made["rec"]))


@check("recording.CreateRecordingJob", "recording.SetRecordingJobMode", "recording.DeleteRecordingJob", allow="write")
def job_cycle(ctx):
    made = {}

    def create():
        config = f"<tt:RecordingToken>{x(recording_token(ctx))}</tt:RecordingToken><tt:Mode>Idle</tt:Mode><tt:Priority>1</tt:Priority>"
        made["job"] = text(ok(recording.CreateRecordingJob(ctx.c, config), "CreateRecordingJob"), "trc:JobToken")
    step(ctx, "recording.CreateRecordingJob", create)
    if not made.get("job"):
        ctx.results["recording.SetRecordingJobMode"] = ctx.results["recording.DeleteRecordingJob"] = ("SKIP", "no temporary job")
        return
    try:
        step(ctx, "recording.SetRecordingJobMode", lambda: do(ctx, recording, "SetRecordingJobMode", made["job"], "Idle"))
    finally:
        step(ctx, "recording.DeleteRecordingJob", lambda: do(ctx, recording, "DeleteRecordingJob", made["job"]))


writer("replay.SetReplayConfiguration", "write", echo(replay, "GetReplayConfiguration", "SetReplayConfiguration",
       lambda c, r: [text(r, ".//tt:SessionTimeout", "PT60S")]))


def search_cycle(ctx, find_op, results_op, *args):
    token = text(ok(getattr(search, find_op)(ctx.c, *args), find_op), "tse:SearchToken")
    assert token, "no SearchToken"
    step(ctx, f"search.{results_op}", lambda: do(ctx, search, results_op, token))
    step(ctx, "search.EndSearch", lambda: do(ctx, search, "EndSearch", token))


@check("search.FindRecordings", "search.GetRecordingSearchResults", "search.EndSearch")
def find_recordings(ctx):
    step(ctx, "search.FindRecordings", lambda: search_cycle(ctx, "FindRecordings", "GetRecordingSearchResults", ""))
    if ctx.results["search.FindRecordings"][0] != "PASS":
        ctx.results.setdefault("search.GetRecordingSearchResults", ("SKIP", "FindRecordings failed"))
        ctx.results.setdefault("search.EndSearch", ("SKIP", "FindRecordings failed"))


@check("search.FindEvents", "search.GetEventSearchResults")
def find_events(ctx):
    step(ctx, "search.FindEvents", lambda: search_cycle(ctx, "FindEvents", "GetEventSearchResults", now(-1)))
    ctx.results.setdefault("search.GetEventSearchResults", ("SKIP", "FindEvents failed"))


@check("search.XPathDialect")
def xpath(ctx):
    query = ('<tt:RecordingInformationFilter>boolean(//Track[TrackType = "Video"])</tt:RecordingInformationFilter>')
    token = text(ok(search.FindRecordings(ctx.c, query), "FindRecordings"), "tse:SearchToken")
    search.EndSearch(ctx.c, token)


@check("receiver.CreateReceiver", "receiver.ConfigureReceiver", "receiver.SetReceiverMode", "receiver.DeleteReceiver", allow="write")
def receiver_cycle(ctx):
    made = {}
    config = ("<tt:Mode>NeverConnect</tt:Mode><tt:MediaUri>rtsp://192.0.2.1/test</tt:MediaUri><tt:StreamSetup>"
              "<tt:Stream>RTP-Unicast</tt:Stream><tt:Transport><tt:Protocol>RTSP</tt:Protocol></tt:Transport></tt:StreamSetup>")
    step(ctx, "receiver.CreateReceiver", lambda: made.update(
        token=text(ok(receiver.CreateReceiver(ctx.c, config), "CreateReceiver"), "trv:Receiver/tt:Token")))
    if not made.get("token"):
        for i in ("receiver.ConfigureReceiver", "receiver.SetReceiverMode", "receiver.DeleteReceiver"):
            ctx.results[i] = ("SKIP", "no temporary receiver")
        return
    try:
        step(ctx, "receiver.ConfigureReceiver", lambda: do(ctx, receiver, "ConfigureReceiver", made["token"], config))
        step(ctx, "receiver.SetReceiverMode", lambda: do(ctx, receiver, "SetReceiverMode", made["token"], "NeverConnect"))
    finally:
        step(ctx, "receiver.DeleteReceiver", lambda: do(ctx, receiver, "DeleteReceiver", made["token"]))


# ==================================================================== events ===
PULL = "http://www.onvif.org/ver10/events/wsdl/PullPointSubscription/"
MANAGER = "http://docs.oasis-open.org/wsn/bw-2/SubscriptionManager/"


def pull_point(ctx, filter_xml=""):
    r = ok(events.CreatePullPointSubscription(ctx.c, filter_xml), "CreatePullPointSubscription")
    return notify.reference(ctx.c, r)


def drop(ctx, url, headers):
    ok(events.Unsubscribe(ctx.c, url=url, headers=headers(MANAGER + "UnsubscribeRequest")), "Unsubscribe")


@check("events.CreatePullPointSubscription", "events.PullMessages", "events.SetSynchronizationPoint", "events.Unsubscribe")
def pull_cycle(ctx):
    made = {}
    step(ctx, "events.CreatePullPointSubscription", lambda: made.update(ref=pull_point(ctx)))
    others = ("events.SetSynchronizationPoint", "events.PullMessages", "events.Unsubscribe")
    if "ref" not in made:
        for i in others:
            ctx.results[i] = ("SKIP", "no pull point")
        return
    url, h = made["ref"]
    step(ctx, others[0], lambda: ok(events.SetSynchronizationPoint(ctx.c, url=url, headers=h(PULL + "SetSynchronizationPointRequest")),
                                    "SetSynchronizationPoint") is None)
    step(ctx, others[1], lambda: ok(events.PullMessages(ctx.c, 10, url=url, headers=h(PULL + "PullMessagesRequest")), "PullMessages") is None)
    step(ctx, others[2], lambda: drop(ctx, url, h))


# ===================================================== settings written back ===
def entries_of(ip_filter_element):
    return "".join(retag(e, f"tt:{e.tag.split('}')[1]}") for e in ip_filter_element if e.tag.split("}")[1] != "Type")


@check("device.SetIPAddressFilter", "device.AddIPAddressFilter", "device.RemoveIPAddressFilter", allow="disruptive")
def ip_filter(ctx):
    """Only ever adds a documentation address, and never to an empty allow list (that would lock everyone out)."""
    current = child(ok(device.GetIPAddressFilter(ctx.c), "GetIPAddressFilter"))
    kind, entries = text(current, "tt:Type", "Deny"), entries_of(current)
    test = "<tt:IPv4Address><tt:Address>192.0.2.123</tt:Address><tt:PrefixLength>32</tt:PrefixLength></tt:IPv4Address>"
    step(ctx, "device.SetIPAddressFilter", lambda: do(ctx, device, "SetIPAddressFilter", kind, entries))
    use = kind
    if kind == "Allow" and not entries:
        use = "Deny"
        do(ctx, device, "SetIPAddressFilter", use, "")
    try:
        step(ctx, "device.AddIPAddressFilter", lambda: do(ctx, device, "AddIPAddressFilter", use, test))
        if ctx.results["device.AddIPAddressFilter"][0] == "PASS":
            step(ctx, "device.RemoveIPAddressFilter", lambda: do(ctx, device, "RemoveIPAddressFilter", use, test))
        else:
            ctx.results["device.RemoveIPAddressFilter"] = ("SKIP", "Add failed, so there is no temporary entry to remove")
    finally:
        do(ctx, device, "SetIPAddressFilter", kind, entries)


@check("device.SetGeoLocation", "device.DeleteGeoLocation", allow="write")
def geo_location(ctx):
    saved = "".join(retag(e, "tds:Location") for e in ok(device.GetGeoLocation(ctx.c), "GetGeoLocation"))
    value = saved or '<tds:Location Entity="Device"><tt:GeoLocation lon="0" lat="0" elevation="0"/></tds:Location>'
    step(ctx, "device.SetGeoLocation", lambda: do(ctx, device, "SetGeoLocation", value))
    try:
        step(ctx, "device.DeleteGeoLocation", lambda: do(ctx, device, "DeleteGeoLocation", value))
    finally:
        if saved:
            do(ctx, device, "SetGeoLocation", saved)


def snmp(ctx, r):
    if any(e.tag.endswith(("}User", "}Community", "}CommunityString")) for e in r.iter()):
        raise Skip("SNMP users or communities have secrets that may not survive a write-back, so they were left alone")
    return [retag(child(r), "tds:SNMPConfiguration")]


writer("device.SetSNMPConfiguration", "write", echo(device, "GetSNMPConfiguration", "SetSNMPConfiguration", snmp))
writer("device.SetAccessPolicy", "write", echo(device, "GetAccessPolicy", "SetAccessPolicy",
       lambda c, r: [inner(child(r), "tt")]))
writer("device.SetPasswordComplexityConfiguration", "write",
       echo(device, "GetPasswordComplexityConfiguration", "SetPasswordComplexityConfiguration", lambda c, r: [inner(r, "tds")]))
writer("device.SetPasswordHistoryConfiguration", "write",
       echo(device, "GetPasswordHistoryConfiguration", "SetPasswordHistoryConfiguration",
            lambda c, r: [text(r, "tds:Enabled"), text(r, "tds:Length")]))
writer("device.SetAuthFailureWarningConfiguration", "write",
       echo(device, "GetAuthFailureWarningConfiguration", "SetAuthFailureWarningConfiguration",
            lambda c, r: [text(r, "tds:Enabled"), text(r, "tds:MonitorPeriod"), text(r, "tds:MaxAuthFailures")]))


def set_remote_user(ctx):
    if len(ok(device.GetRemoteUser(ctx.c), "GetRemoteUser")):
        raise Skip("a remote user is configured and its password cannot be read back, so it was left alone")
    name = "onvif_t_" + secrets.token_hex(3)
    try:
        do(ctx, device, "SetRemoteUser", f"<tds:RemoteUser><tt:Username>{name}</tt:Username><tt:Password>Aa1!{secrets.token_urlsafe(9)}"
                                         "</tt:Password><tt:UseDerivedPassword>false</tt:UseDerivedPassword></tds:RemoteUser>")
    finally:
        do(ctx, device, "SetRemoteUser", "")       # no RemoteUser element removes it


writer("device.SetRemoteUser", "write", set_remote_user)


@check("device.CreateStorageConfiguration", "device.SetStorageConfiguration", "device.DeleteStorageConfiguration", allow="write")
def storage_cycle(ctx):
    """Works only on a temporary entry; existing storage (and its password) is never rewritten."""
    ids = ("device.CreateStorageConfiguration", "device.SetStorageConfiguration", "device.DeleteStorageConfiguration")
    made = {}

    def create():
        errors = []
        for kind, data in (("NFS", "<tds:StorageUri>nfs://192.0.2.1/onvif_test</tds:StorageUri>"),
                           ("LocalStorage", "<tds:LocalPath>/tmp/onvif_test</tds:LocalPath>")):
            try:
                r = ok(device.CreateStorageConfiguration(ctx.c, kind, data), "CreateStorageConfiguration")
                made.update(token=text(r, "tds:Token"), kind=kind, data=data)
                return f"temporary {kind} entry"
            except SoapFault as e:
                errors.append(f"{kind}: {e}")
        raise AssertionError("; ".join(errors))
    step(ctx, ids[0], create)
    if not made.get("token"):
        ctx.results[ids[1]] = ctx.results[ids[2]] = ("SKIP", "no temporary storage configuration")
        return
    try:
        step(ctx, ids[1], lambda: do(ctx, device, "SetStorageConfiguration",
             f'<tds:StorageConfiguration token="{x(made["token"])}"><tds:Data type="{made["kind"]}">{made["data"]}'
             "</tds:Data></tds:StorageConfiguration>"))
    finally:
        step(ctx, ids[2], lambda: do(ctx, device, "DeleteStorageConfiguration", made["token"]))


def seek(ctx):
    url, h = pull_point(ctx)
    try:
        ok(events.Seek(ctx.c, now(-1), url=url, headers=h(PULL + "SeekRequest")), "Seek")
    finally:
        drop(ctx, url, h)


check("events.Seek")(seek)


TEMP_RECORDING = ("<tt:Source><tt:SourceId>urn:onvif:tester</tt:SourceId><tt:Name>onvif_t</tt:Name><tt:Location>test</tt:Location>"
                  "<tt:Description>test</tt:Description><tt:Address>urn:onvif:tester</tt:Address></tt:Source>"
                  "<tt:Content>test</tt:Content><tt:MaximumRetentionTime>PT0S</tt:MaximumRetentionTime>")


@contextlib.contextmanager
def some_recording(ctx):
    """An existing recording, or a temporary one that is deleted afterwards."""
    token = text(ok(recording.GetRecordings(ctx.c), "GetRecordings"), ".//tt:RecordingToken")
    if token:
        yield token
        return
    token = text(ok(recording.CreateRecording(ctx.c, TEMP_RECORDING), "CreateRecording"), "trc:RecordingToken")
    try:
        yield token
    finally:
        do(ctx, recording, "DeleteRecording", token)


def set_recording(ctx):
    with some_recording(ctx) as token:
        r = ok(recording.GetRecordingConfiguration(ctx.c, token), "GetRecordingConfiguration")
        do(ctx, recording, "SetRecordingConfiguration", token, retag(child(r), "trc:RecordingConfiguration"))


def set_track(ctx):
    with some_recording(ctx) as token:
        items = ok(recording.GetRecordings(ctx.c), "GetRecordings")
        item = next((i for i in items if text(i, "tt:RecordingToken") == token), None)
        track, temporary = text(item, ".//tt:TrackToken"), False
        if not track:
            r = recording.CreateTrack(ctx.c, token, "<tt:TrackType>Video</tt:TrackType><tt:Description>t</tt:Description>")
            track, temporary = text(ok(r, "CreateTrack"), "trc:TrackToken"), True
        try:
            r = ok(recording.GetTrackConfiguration(ctx.c, token, track), "GetTrackConfiguration")
            do(ctx, recording, "SetTrackConfiguration", token, track, retag(child(r), "trc:TrackConfiguration"))
        finally:
            if temporary:
                do(ctx, recording, "DeleteTrack", token, track)


def set_job(ctx):
    def write_back(job):
        r = ok(recording.GetRecordingJobConfiguration(ctx.c, job), "GetRecordingJobConfiguration")
        do(ctx, recording, "SetRecordingJobConfiguration", job, retag(child(r), "trc:JobConfiguration"))

    job = text(ok(recording.GetRecordingJobs(ctx.c), "GetRecordingJobs"), ".//tt:JobToken")
    if job:
        return write_back(job)
    with some_recording(ctx) as token:
        config = f"<tt:RecordingToken>{x(token)}</tt:RecordingToken><tt:Mode>Idle</tt:Mode><tt:Priority>1</tt:Priority>"
        job = text(ok(recording.CreateRecordingJob(ctx.c, config), "CreateRecordingJob"), "trc:JobToken")
        try:
            write_back(job)
        finally:
            do(ctx, recording, "DeleteRecordingJob", job)


writer("recording.SetRecordingConfiguration", "write", set_recording)
writer("recording.SetTrackConfiguration", "write", set_track)
writer("recording.SetRecordingJobConfiguration", "write", set_job)


def filtered(ctx, filter_body):
    url, h = pull_point(ctx, f"<tev:Filter>{filter_body}</tev:Filter>")
    ok(events.PullMessages(ctx.c, 5, url=url, headers=h(PULL + "PullMessagesRequest")), "PullMessages")
    drop(ctx, url, h)


@check("events.TopicFilter")
def topic_filter(ctx):
    roots = sorted({t.split("/")[0] for t in ctx.topics()})
    if not roots:
        raise LookupError("device reports no topics")
    filtered(ctx, '<wsnt:TopicExpression Dialect="http://www.onvif.org/ver10/tev/topicExpression/ConcreteSet">'
                  f"tns1:{x(roots[0])}//.</wsnt:TopicExpression>")


check("events.MessageContentFilter")(lambda ctx: filtered(ctx,
    '<wsnt:MessageContent Dialect="http://www.onvif.org/ver10/tev/messageContentFilter/ItemFilter">'
    'boolean(//tt:SimpleItem[@Name="IsMotion"])</wsnt:MessageContent>'))


@check("events.Renew")
def renew(ctx):
    url, h = pull_point(ctx)
    ok(notify.Renew(ctx.c, url, h), "Renew")
    drop(ctx, url, h)


@check("events.Subscribe", "events.Notify")
def base_notification(ctx):
    consumer = notify.Consumer(ctx.c.host)
    made = {}
    try:
        step(ctx, "events.Subscribe", lambda: made.update(
            ref=notify.reference(ctx.c, ok(notify.Subscribe(ctx.c, consumer.url), "Subscribe"))))
        if "ref" not in made:
            ctx.results["events.Notify"] = ("SKIP", "Subscribe failed")
            return
        url, h = made["ref"]

        def receive():
            events.SetSynchronizationPoint(ctx.c, url=url, headers=h(PULL + "SetSynchronizationPointRequest"))
            consumer.wait()
        step(ctx, "events.Notify", receive)
        try:
            drop(ctx, url, h)
        except Exception:
            pass
    finally:
        consumer.close()


@check("events.AddEventBroker", "events.DeleteEventBroker", "events.MQTTPublish", allow="write")
def broker(ctx):
    ids = ("events.AddEventBroker", "events.MQTTPublish", "events.DeleteEventBroker")
    if not ctx.mqtt_broker:
        for i in ids:
            ctx.results[i] = ("SKIP", "pass --mqtt-broker mqtt://host:1883 to test MQTT")
        return
    prefix = "onvif_t_" + secrets.token_hex(3)
    listener = notify.Mqtt(ctx.mqtt_broker, prefix)
    step(ctx, ids[0], lambda: do(ctx, events, "AddEventBroker", ctx.mqtt_broker, prefix))
    try:
        step(ctx, ids[1], listener.wait_publish)
    finally:
        step(ctx, ids[2], lambda: do(ctx, events, "DeleteEventBroker", ctx.mqtt_broker))
        listener.sock.close()


def topic_check(path):
    def run(ctx):
        want = path.split(":", 1)[1]
        assert any(t == want or t.endswith("/" + want) for t in ctx.topics()), f"{path} is not in GetEventProperties"
        return "advertised in GetEventProperties (the event itself was not triggered)"
    return run


def register_topics(all_rows):
    for r in all_rows:
        if r["check"].startswith("topic."):
            check(r["check"])(topic_check(r["check"][len("topic."):]))


# ================================================================== streaming ===
def stream_uri(ctx, transport, kind):
    """Ask Media2 (Profiles T, M) or Media (S, G) for a URI suited to the transport."""
    if transport == "websocket":
        uri = ctx.cap(media2, "RTSPWebSocketUri")
        assert uri, "no RTSPWebSocketUri capability"
        return uri
    wanted = {"video": "VideoEncoder", "audio": "Audio", "metadata": "Metadata"}[kind]
    if "media2" in ctx.c.services:
        protocol = {"udp": "RtspUnicast", "tcp": "RTSP", "http": "RtspOverHttp", "https": "RtspOverHttp",
                    "multicast": "RtspMulticast", "rtsps": "RtspsUnicast"}[transport]
        profile = ctx.profile2(None if kind == "video" else ("AudioEncoder" if kind == "audio" else "Metadata"))
        uri = text(ok(media2.GetStreamUri(ctx.c, profile, protocol), "GetStreamUri"), "tr2:Uri")
    else:
        stream = "RTP-Multicast" if transport == "multicast" else "RTP-Unicast"
        protocol = {"udp": "UDP", "multicast": "UDP", "tcp": "RTSP", "http": "HTTP", "https": "HTTP", "rtsps": "RTSP"}[transport]
        uri = text(ok(media.GetStreamUri(ctx.c, ctx.profile(), stream, protocol), "GetStreamUri"), ".//tt:Uri")
    assert uri, f"empty stream URI ({wanted})"
    return uri


def open_stream(ctx, uri, transport):
    u = urlsplit(uri)
    if transport == "https":
        base = urlsplit(ctx.c.services["device"])
        port = base.port if ctx.c.https and base.port else 443
        uri = f"https://{u.hostname}:{port}{u.path}" + (f"?{u.query}" if u.query else "")
    wire = {"rtsps": "tcp"}.get(transport, transport)
    if u.scheme == "rtsps":
        wire = "tcp"                                   # RTSPS: media is interleaved inside TLS
    return Rtsp(uri, ctx.c.user, ctx.c.password, wire, ctx.verify, ctx.c.timeout, host=ctx.c.host, log=ctx.c.log)


def play(ctx, transport, kind="video", uri=None, **kw):
    uri = uri or stream_uri(ctx, transport, kind)
    if transport == "rtsps":
        assert uri.lower().startswith("rtsps://"), f"RTSPS requested but device returned {uri.split(':')[0]}://"
    s = open_stream(ctx, uri, transport)
    try:
        sdp_kind = {"metadata": "application"}.get(kind, kind)
        return s.play(sdp_kind, ctx.media_seconds, **kw)
    finally:
        s.close()


@check("media.GetStreamUri")
def media_stream_uri(ctx):
    r = ok(media.GetStreamUri(ctx.c, ctx.profile(), "RTP-Unicast", "RTSP"), "GetStreamUri")
    assert text(r, ".//tt:Uri"), "empty Uri"
    return text(r, ".//tt:Uri")


@check("media2.GetStreamUri")
def media2_stream_uri(ctx):
    uri = text(ok(media2.GetStreamUri(ctx.c, ctx.profile2(), "RTSP"), "GetStreamUri"), "tr2:Uri")
    assert uri, "empty Uri"
    return uri


def stream_check(transport, kind, **kw):
    def run(ctx):
        r = play(ctx, transport, kind, **kw)
        return f"{r['codec']}, {r['packets']} RTP packets" if not kw.get("backchannel") else "backchannel session set up"
    return run


for prefix, kind in (("video", "video"), ("audio", "audio"), ("metadata", "metadata")):
    for t in ("udp", "tcp", "http", "https", "websocket", "multicast"):
        check(f"{prefix}.{t}")(stream_check(t, kind))
check("video.rtsps")(stream_check("rtsps", "video"))
check("stream.rtsp")(stream_check("tcp", "video"))
check("metadata.rtsp")(stream_check("tcp", "metadata"))
for t in ("udp", "tcp", "http", "https", "websocket"):
    check(f"backchannel.{t}")(stream_check(t, "audio", backchannel=True))
check("backchannel.rtsp")(stream_check("tcp", "audio", backchannel=True))

CODECS = {"h264": ("video", ("H264",)), "h265": ("video", ("H265",)), "mpeg4": ("video", ("MP4V-ES",)),
          "mjpeg": ("video", ("JPEG",)), "g711": ("audio", ("PCMU", "PCMA")), "g726": ("audio", ("G726", "G726-16", "G726-24", "G726-32", "G726-40")),
          "aac": ("audio", ("MPEG4-GENERIC", "MP4A-LATM"))}


def codec_check(names, kind):
    def run(ctx):
        seen = []
        if "media2" in ctx.c.services:
            candidates = [(p.get("token"), "m2") for p in ctx.call(media2, "GetProfiles", "<tr2:Type>All</tr2:Type>")]
        else:
            candidates = [(t, "m1") for t in ctx.tokens(media, "GetProfiles")]
        for token, version in candidates:
            try:
                if version == "m2":
                    uri = text(media2.GetStreamUri(ctx.c, token, "RTSP"), "tr2:Uri")
                else:
                    uri = text(media.GetStreamUri(ctx.c, token, "RTP-Unicast", "RTSP"), ".//tt:Uri")
                r = play(ctx, "tcp", kind, uri=uri)
                seen.append(r["codec"])
                if r["codec"] in names:
                    return f"profile {token}: {r['codec']}, {r['packets']} RTP packets"
            except Exception as e:
                seen.append(f"{token}: {e}")
        raise AssertionError(f"no media profile streams {names[0]} (saw: {seen[:4]})")
    return run


for name, (kind, names) in CODECS.items():
    check(f"stream.{name}")(codec_check(names, kind))


@check("stream.jpeg_extension")
def jpeg_extension(ctx):
    r = play(ctx, "tcp", "video")
    assert r["codec"] == "JPEG", "first profile is not JPEG"
    assert 0xFFD8 in r["extensions"], "no ONVIF JPEG RTP header extension (0xFFD8) seen"


@check("stream.replay")
def replay_stream(ctx):
    uri = text(ok(replay.GetReplayUri(ctx.c, recording_token(ctx)), "GetReplayUri"), "trp:Uri")
    s = open_stream(ctx, uri, "tcp")
    try:
        r = s.play("video", ctx.media_seconds, replay=True)
        assert 0xABAC in r["extensions"], "replay RTP lacks the ONVIF header extension (0xABAC)"
        return f"{r['codec']}, {r['packets']} RTP packets"
    finally:
        s.close()


def metadata_capture(ctx):
    return ctx.get("metadata_capture", lambda: play(ctx, "tcp", "metadata", want=200)["payload"])


def metadata_element(tag):
    def run(ctx):
        import re
        if not re.search(rb"<(?:\w+:)?" + tag.encode() + rb"[\s/>]", metadata_capture(ctx)):
            raise Skip(f"no <{tag}> seen during capture; put a matching object in view or raise --media-seconds")
        return f"<{tag}> present in the live metadata stream"
    return run


for tag in ("Class", "HumanFace", "HumanBody", "VehicleInfo", "LicensePlateInfo", "GeoLocation"):
    check(f"meta.{tag}")(metadata_element(tag))
check("meta.ImageURI")(metadata_element("ImageUri"))
check("meta.ImageBase64")(metadata_element("Image"))
