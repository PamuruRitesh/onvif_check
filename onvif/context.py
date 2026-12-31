"""Run state: connection bootstrap, cached lookups and conditional-feature detection."""
import datetime
from urllib.parse import urlsplit, urlunsplit

from .soap import SoapFault, find, findall, text
from .services import analytics, device, deviceio, events, imaging, media, media2, ptz, recording

NAMESPACES = {
    "device": "http://www.onvif.org/ver10/device/wsdl", "events": "http://www.onvif.org/ver10/events/wsdl",
    "media": "http://www.onvif.org/ver10/media/wsdl", "media2": "http://www.onvif.org/ver20/media/wsdl",
    "ptz": "http://www.onvif.org/ver20/ptz/wsdl", "imaging": "http://www.onvif.org/ver20/imaging/wsdl",
    "analytics": "http://www.onvif.org/ver20/analytics/wsdl", "deviceio": "http://www.onvif.org/ver10/deviceIO/wsdl",
    "recording": "http://www.onvif.org/ver10/recording/wsdl", "search": "http://www.onvif.org/ver10/search/wsdl",
    "replay": "http://www.onvif.org/ver10/replay/wsdl", "receiver": "http://www.onvif.org/ver10/receiver/wsdl",
}


def yes(value):
    return str(value).strip().lower() not in ("", "false", "0", "none")


class Context:
    def __init__(self, client, allow=(), claims=None, mqtt_broker=None, media_seconds=4, verify=True):
        self.c, self.allow, self.claims = client, set(allow), claims or {}
        self.mqtt_broker, self.media_seconds, self.verify = mqtt_broker, media_seconds, verify
        self.cache, self.results = {}, {}
        self.device_info, self.bootstrap_error = {}, None

    # -- bootstrap ----------------------------------------------------------
    def rewrite(self, url):
        """Keep the path the device advertises but connect to the address the user gave."""
        base, u = urlsplit(self.c.services["device"]), urlsplit(url)
        return urlunsplit((base.scheme, base.netloc, u.path, u.query, ""))

    def bootstrap(self):
        try:                                   # anonymous call; also fixes WS-Security clock skew
            r = device.GetSystemDateAndTime(self.c, auth="none")
            d, t = find(r, ".//tt:UTCDateTime/tt:Date"), find(r, ".//tt:UTCDateTime/tt:Time")
            if d is not None and t is not None:
                then = datetime.datetime(int(text(d, "tt:Year")), int(text(d, "tt:Month")), int(text(d, "tt:Day")),
                                         int(text(t, "tt:Hour")), int(text(t, "tt:Minute")), int(text(t, "tt:Second")),
                                         tzinfo=datetime.timezone.utc)
                self.c.clock_offset = then - datetime.datetime.now(datetime.timezone.utc)
        except SoapFault:
            pass
        r = device.GetDeviceInformation(self.c)     # raises on wrong address or credentials
        self.device_info = {e.tag.split("}")[1]: (e.text or "") for e in r}
        try:
            for s in findall(device.GetServices(self.c, include=False), "tds:Service"):
                for name, ns in NAMESPACES.items():
                    if text(s, "tds:Namespace") == ns and name != "device":
                        self.c.services[name] = self.rewrite(text(s, "tds:XAddr"))
        except SoapFault:                           # Profile S devices may only have GetCapabilities
            caps = device.GetCapabilities(self.c)
            for name, tag in (("events", "Events"), ("media", "Media"), ("ptz", "PTZ"), ("imaging", "Imaging"),
                              ("analytics", "Analytics")):
                address = text(caps, f".//tt:{tag}/tt:XAddr")
                if address:
                    self.c.services[name] = self.rewrite(address)

    # -- cached lookups -----------------------------------------------------
    def get(self, key, fn):
        if key not in self.cache:
            start = len(self.c.log)
            try:
                result = (True, fn())
            except Exception as e:
                result = (False, e)
            self.cache[key] = result + (self.c.log[start:],)
        else:
            self.c.log.extend(self.cache[key][2])       # same proof for every test that relies on it
        ok, value, _ = self.cache[key]
        if not ok:
            raise value
        return value

    def call(self, module, op, *args):
        return self.get((module.__name__, op) + args, lambda: getattr(module, op)(self.c, *args))

    def items(self, module, op, *args):
        return list(self.call(module, op, *args))

    def tokens(self, module, op, *args):
        return [e.get("token") for e in self.items(module, op, *args) if e.get("token")]

    def first(self, module, op, what, *args):
        found = self.tokens(module, op, *args)
        if not found:
            raise LookupError(f"no {what} on the device to test with")
        return found[0]

    def profile(self):
        return self.first(media, "GetProfiles", "media profile")

    def profile2(self, containing=None):
        profiles = findall(self.call(media2, "GetProfiles", "<tr2:Type>All</tr2:Type>"), "tr2:Profiles")
        for p in profiles:
            if containing is None or find(p, f".//tr2:{containing}") is not None:
                return p.get("token")
        raise LookupError(f"no media2 profile with {containing or 'any configuration'}")

    def ptz_profile(self):
        if "media2" in self.c.services:
            return self.profile2("PTZ")
        for p in self.items(media, "GetProfiles"):
            if find(p, "tt:PTZConfiguration") is not None:
                return p.get("token")
        raise LookupError("no media profile with a PTZ configuration")

    def video_source(self):
        if "deviceio" in self.c.services:
            r = self.call(deviceio, "GetVideoSources")
            token = text(r, "tmd:Token")
            if token:
                return token
        return self.first(media, "GetVideoSources", "video source")

    def topics(self):
        """All topic paths in GetEventProperties, e.g. 'VideoSource/MotionAlarm'."""
        def walk(node, prefix):
            for child in node:
                if not isinstance(child.tag, str) or "MessageDescription" in child.tag:
                    continue
                path = f"{prefix}/{child.tag.split('}')[-1]}".lstrip("/")
                yield path
                yield from walk(child, path)
        r = self.call(events, "GetEventProperties")
        topic_set = find(r, ".//{*}TopicSet")
        return set() if topic_set is None else set(walk(topic_set, ""))

    def scopes(self):
        return [text(s, "tt:ScopeItem") for s in self.call(device, "GetScopes")]

    # -- conditional features ----------------------------------------------
    def feature(self, name):
        """True / False = the device does / does not declare it. None = could not tell."""
        if name is None:
            return True
        if name in self.claims:
            return self.claims[name]
        try:
            return self._detect(name)
        except Exception:
            return None

    def cap(self, module, attribute):
        """Attribute of a service capability; None when the service or attribute is absent."""
        service = module.__name__.split(".")[-1]
        if service not in self.c.services and service != "device":
            return None
        for e in self.call(module, "GetServiceCapabilities").iter():
            if attribute in e.attrib:
                return e.attrib[attribute]
        return None

    def _detect(self, f):
        has = lambda s: s in self.c.services
        device_flags = {"ntp": "NTP", "dynamic_dns": "DynDNS", "zero_config": "ZeroConfiguration", "ip_filter": "IPFilter",
                        "dot11": "Dot11Configuration", "hostname_dhcp": "HostnameFromDHCP", "system_backup": "SystemBackup",
                        "geo_location": "GeoLocationEntities", "access_policy": "AccessPolicyConfig", "snmp": "SNMP",
                        "remote_user": "RemoteUserHandling", "password_complexity": "PasswordComplexity",
                        "password_history": "MaxPasswordHistory", "auth_failure_warnings": "AuthFailureWarnings",
                        "storage_config": "StorageConfiguration", "device_aux": "AuxiliaryCommands"}
        if f in device_flags:
            return yes(self.cap(device, device_flags[f]))
        if f == "user_config":
            return not yes(self.cap(device, "UserConfigNotSupported"))
        if f == "renew":
            return yes(self.cap(events, "MaxNotificationProducers"))
        if f == "persistent_events":
            return yes(self.cap(events, "PersistentNotificationStorage"))
        if f == "mqtt":
            return yes(self.cap(events, "MaxEventBrokers"))
        if f == "events":
            return has("events")
        if f in ("receiver",):
            return has("receiver")
        if f == "https":
            return yes(self.cap(device, "TLS1.2")) or yes(self.cap(device, "TLS1.1")) or self.c.https
        if f == "websocket":
            return bool(self.cap(media2, "RTSPWebSocketUri")) if has("media2") else False
        if f == "multicast":
            return yes(self.cap(media2 if has("media2") else media, "RTPMulticast"))
        if f in ("audio", "onboard_audio"):
            if has("deviceio"):
                return bool(findall(self.call(deviceio, "GetAudioSources"), "tmd:Token"))
            return bool(self.tokens(media, "GetAudioSources")) if has("media") else False
        if f == "audio_out":
            return bool(findall(self.call(deviceio, "GetAudioOutputs"), "tmd:Token")) if has("deviceio") else False
        if f == "onboard_source":
            return bool(self.tokens(media, "GetVideoSources")) if has("media") else False
        if f == "video":
            return bool(self.video_source())
        if f in ("mpeg4", "h264", "g726", "aac"):
            family = "Video" if f in ("mpeg4", "h264") else "Audio"
            want = {"mpeg4": ("MPEG4", "MPV4-ES"), "h264": ("H264",), "g726": ("G726",), "aac": ("AAC", "MP4A-LATM", "MPEG4-GENERIC")}[f]
            if has("media2"):
                found = [e.text.upper() for e in self.call(media2, f"Get{family}EncoderConfigurationOptions", "").iter("{*}Encoding")]
            else:
                if family == "Audio" and not self.feature("audio"):
                    return False
                r = self.call(media, f"Get{family}EncoderConfigurationOptions", "", "")
                found = [e.tag.split("}")[1].upper() for e in r.iter() if isinstance(e.tag, str)]
                found += [(e.text or "").upper() for e in r.iter("{*}Encoding")]
            return any(w in found for w in want)
        if f == "relay":
            return bool(len(self.call(device, "GetRelayOutputs")))
        if f == "digital_input":
            return bool(len(self.call(deviceio, "GetDigitalInputs"))) if has("deviceio") else False
        if f.startswith("ptz"):
            if not has("ptz"):
                return False
            nodes = self.items(ptz, "GetNodes")
            if f == "ptz":
                return bool(nodes)
            tags = {e.tag.split("}")[1] for n in nodes for e in n.iter() if isinstance(e.tag, str)}
            spaces = {"ptz_absolute": ("AbsolutePanTiltPositionSpace", "AbsoluteZoomPositionSpace"),
                      "ptz_relative": ("RelativePanTiltTranslationSpace", "RelativeZoomTranslationSpace"),
                      "ptz_continuous": ("ContinuousPanTiltVelocitySpace", "ContinuousZoomVelocitySpace")}
            if f in spaces:
                return bool(tags & set(spaces[f]))
            if f == "ptz_presets":
                return any(int(text(n, "tt:MaximumNumberOfPresets", "0")) > 0 for n in nodes)
            if f == "ptz_home":
                return any(yes(text(n, "tt:HomeSupported")) for n in nodes)
            if f == "ptz_configurable_home":
                return any(not yes(n.get("FixedHomePosition")) for n in nodes)
            if f == "ptz_aux":
                return "AuxiliaryCommands" in tags
        if f == "focus":
            return has("imaging") and bool(len(find(self.call(imaging, "GetMoveOptions", self.video_source()), "timg:MoveOptions")))
        if f == "video_source_mode":
            return has("media2") and bool(len(self.call(media2, "GetVideoSourceModes", self.video_source())))
        if f == "osd_image":
            r = self.call(media2, "GetOSDOptions", self.first(media2, "GetVideoSourceConfigurations", "video source configuration"))
            return any((e.text or "") == "Image" for e in r.iter("{*}Type"))
        if f == "profile_management":
            return yes(self.cap(media2, "MaximumNumberOfProfiles"))
        if f == "analytics":
            return has("analytics")
        if f in ("rules", "motion_region"):
            if not has("analytics"):
                return False
            names = [e.get("Name", "") for e in self.call(analytics, "GetSupportedRules",
                     self.first(media2, "GetAnalyticsConfigurations", "analytics configuration")).iter("{*}RuleDescription")]
            return any("MotionRegion" in n for n in names) if f == "motion_region" else bool(names)
        if f == "rule_options":
            return yes(self.cap(analytics, "RuleOptionsSupported"))
        if f == "module_options":
            return yes(self.cap(analytics, "AnalyticsModuleOptionsSupported"))
        if f in ("modify_rules", "modify_modules"):
            return has("analytics")
        if f == "image_sending":
            return bool(self.cap(analytics, "ImageSendingType"))
        metadata = {"class_metadata": "Class", "face_metadata": "HumanFace", "body_metadata": "HumanBody",
                    "vehicle_metadata": "VehicleInfo", "plate_metadata": "LicensePlateInfo", "geo_metadata": "GeoLocation"}
        if f in metadata:
            if not has("analytics"):
                return False
            r = self.call(analytics, "GetSupportedMetadata")
            return any(e.tag.endswith("}" + metadata[f]) for e in r.iter() if isinstance(e.tag, str))
        events_for = {"face_recognition": "Recognition/Face", "plate_recognition": "Recognition/LicensePlate",
                      "line_counting": "CountAggregation/Counter"}
        if f in events_for:
            return any(t.endswith(events_for[f]) for t in self.topics())
        if f in ("dynamic_recordings", "dynamic_tracks"):
            attribute = "DynamicRecordings" if f == "dynamic_recordings" else "DynamicTracks"
            return yes(self.cap(recording, attribute))
        return None                                 # e.g. jpeg_extension: declare it with --claim
