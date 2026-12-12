"""Prints the Experience Cloud sites whose pages didn't come back in the backup, one per line.

    python3 -I site_check.py <org folder>

A site is listed when the backup manifest (manifest/package-backup-items.xml) names it as an ExperienceBundle
but neither its Aura folder (experiences/<site>) nor its LWR folder (digitalExperiences/site/<site>) exists.
Salesforce refuses an Aura site's pages, without failing the retrieve, when the org's "Enable ExperienceBundle
Metadata API" setting is off, so the backup would otherwise miss them without a word.
"""
import os
import sys
import xml.etree.ElementTree as ET

org = sys.argv[1]
ns = {"m": "http://soap.sforce.com/2006/04/metadata"}
root = ET.parse(os.path.join(org, "manifest", "package-backup-items.xml")).getroot()
sites = []
for t in root.findall("m:types", ns):
    if t.find("m:name", ns).text == "ExperienceBundle":
        sites = [m.text for m in t.findall("m:members", ns)]
base = os.path.join(org, "force-app", "main", "default")
for site in sorted(sites):
    if not (os.path.isdir(os.path.join(base, "experiences", site))
            or os.path.isdir(os.path.join(base, "digitalExperiences", "site", site))):
        print(site)
