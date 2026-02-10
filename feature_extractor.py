# api/feature_extractor.py
import re
import ipaddress
from urllib.parse import urlparse

class FeatureExtraction:
    def __init__(self, url: str):

        if not url.startswith(("http://", "https://")):
            url = "http://" + url

        self.url = url
        self.parsed = urlparse(self.url)
        self.domain = self.parsed.hostname or ""

        self.features = []
        self.features.append(1)   
        self.features.append(self.UsingIP())
        self.features.append(self.LongURL())
        self.features.append(self.ShortURL())
        self.features.append(self.SymbolAt())
        self.features.append(self.Redirecting())
        self.features.append(self.PrefixSuffix())
        self.features.append(self.SubDomains())
        self.features.append(self.HTTPS())
        self.features.append(self.DomainRegLen())
        self.features.append(self.Favicon())
        self.features.append(self.NonStdPort())
        self.features.append(self.HTTPSDomainURL())
        self.features.append(self.RequestURL())
        self.features.append(self.AnchorURL())
        self.features.append(self.LinksInScriptTags())
        self.features.append(self.ServerFormHandler())
        self.features.append(self.InfoEmail())
        self.features.append(self.AbnormalURL())
        self.features.append(self.WebsiteForwarding())
        self.features.append(self.StatusBarCust())
        self.features.append(self.DisableRightClick())
        self.features.append(self.UsingPopupWindow())
        self.features.append(self.IframeRedirection())
        self.features.append(self.AgeofDomain())
        self.features.append(self.DNSRecording())
        self.features.append(self.WebsiteTraffic())
        self.features.append(self.PageRank())
        self.features.append(self.GoogleIndex())
        self.features.append(self.LinksPointingToPage())
        self.features.append(self.StatsReport())

    # ---------------------------------------
    # LIGHTWEIGHT FEATURES (WORK 100% OFFLINE)
    # ---------------------------------------

    def UsingIP(self):
        try:
            ipaddress.ip_address(self.domain)
            return 1
        except:
            return -1

    def LongURL(self):
        length = len(self.url)
        if length < 54: return 1
        if 54 <= length <= 75: return 0
        return -1

    def ShortURL(self):
        short = re.search(r"(bit\.ly|goo\.gl|tinyurl|t\.co|is\.gd|ow\.ly)", self.url, re.I)
        return -1 if short else 1

    def SymbolAt(self):
        return -1 if '@' in self.url else 1

    def Redirecting(self):
        return -1 if self.url.count("//") > 1 else 1

    def PrefixSuffix(self):
        return -1 if "-" in self.domain else 1

    def SubDomains(self):
        parts = self.domain.split(".")
        if len(parts) <= 2: return 1
        if len(parts) == 3: return 0
        return -1

    def HTTPS(self):
        return 1 if self.parsed.scheme == "https" else -1

    # ---------------------------------------
    # HEAVY FEATURES → SAFE DEFAULTS
    # ---------------------------------------

    def DomainRegLen(self): return 0
    def Favicon(self): return 0
    def NonStdPort(self):
        try:
            return 1 if self.parsed.port in (80, 443, None) else -1
        except:
            return 0
    def HTTPSDomainURL(self): return -1 if "https" in self.domain else 1
    def RequestURL(self): return 0
    def AnchorURL(self): return 0
    def LinksInScriptTags(self): return 0
    def ServerFormHandler(self): return 0
    def InfoEmail(self): return -1 if "mailto:" in self.url.lower() else 0
    def AbnormalURL(self): return 0
    def WebsiteForwarding(self): return 0
    def StatusBarCust(self): return 0
    def DisableRightClick(self): return 0
    def UsingPopupWindow(self): return 0
    def IframeRedirection(self): return 0
    def AgeofDomain(self): return 0
    def DNSRecording(self): return 0
    def WebsiteTraffic(self): return 0
    def PageRank(self): return 0
    def GoogleIndex(self): return 0
    def LinksPointingToPage(self): return 0
    def StatsReport(self): return 0

    def getFeaturesList(self):
        return self.features
if __name__ == "__main__":
    f = FeatureExtraction("https://google.com")
    print("Feature count:", len(f.getFeaturesList()))
    print("Features:", f.getFeaturesList())
