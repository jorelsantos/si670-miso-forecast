"""Data prep
Step 2: download raw hourly-ish surface observations for 8 airport stations.
 (a) NOAA ISD / Global Hourly (NCEI) per station-year from the public S3 mirror -> raw/noaa_isd/
 (b) Iowa Environmental Mesonet (IEM) ASOS/METAR archive -> raw/iem_asos/  (used ONLY to cover
     dates after NOAA's Global Hourly files stop, and for an agreement check)
No modeling, no features.
"""
import os, subprocess
RAW = os.path.join(os.path.dirname(__file__), "..", "raw")
ISD = {  # ICAO: (USAF+WBAN, name)
 "KMSP": "72658014922", "KDTW": "72537094847", "KIND": "72438093819", "KSTL": "72434013994",
 "KLIT": "72340313963", "KMSY": "72231012916", "KDSM": "72546014933", "KBTR": "72232013970"}
os.makedirs(f"{RAW}/noaa_isd", exist_ok=True); os.makedirs(f"{RAW}/iem_asos", exist_ok=True)
for icao, sid in ISD.items():
    for y in range(2021, 2026):
        p = f"{RAW}/noaa_isd/{sid}_{y}.csv"
        if not os.path.exists(p):
            subprocess.run(["curl","-s","-o",p,f"https://noaa-global-hourly-pds.s3.amazonaws.com/{y}/{sid}.csv"],check=True)
    p = f"{RAW}/iem_asos/{icao[1:]}_2021-01-01_2026-12-06.csv"
    if not os.path.exists(p):
        url = ("https://mesonet.agron.iastate.edu/cgi-bin/request/asos.py?station=%s&data=tmpf&data=dwpf"
               "&year1=2021&month1=1&day1=1&year2=2026&month2=12&day2=6&tz=Etc/UTC&format=onlycomma"
               "&latlon=no&missing=M&trace=T&direct=no&report_type=3&report_type=4" % icao[1:])
        subprocess.run(["curl","-s","-m","600","-o",p,url],check=True)
