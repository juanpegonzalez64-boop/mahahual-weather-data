import json, math, pathlib, datetime as dt
def read(name):
    return json.loads(pathlib.Path(name).read_text())
def stamp(s):
    t=dt.datetime.fromisoformat(s.replace("Z","+00:00"))
    if t.tzinfo is None: raise ValueError("Missing timezone")
    return t.astimezone(dt.timezone.utc).isoformat()
def number(v):
    if isinstance(v,bool) or not isinstance(v,(int,float)) or not math.isfinite(v): raise ValueError("Invalid number")
    return v
def append(name, key, record, kind):
    p=pathlib.Path(name)
    d=json.loads(p.read_text()) if p.exists() else {"schemaVersion":1,"kind":kind,"records":[]}
    if d["kind"]!=kind or d["schemaVersion"]!=1: raise ValueError("Unexpected schema")
    rows={x[key]:x for x in d["records"]}
    rows.setdefault(record[key],record)
    d["records"]=[rows[k] for k in sorted(rows)]
    p.write_text(json.dumps(d,indent=2,allow_nan=False)+"\n")
def main():
    w=read("mahahual-weather.json")
    if w["stationID"]!="IQUINT129": raise ValueError("Wrong station")
    t=stamp(w["obsTimeUtc"])
    p=number(w["pressureHpa"])
    if not 800<=p<=1100: raise ValueError("Pressure out of range")
    m=read("mahahual-marine.json")
    if m["status"]!="operational" or m["timezone"]!="America/Cancun": raise ValueError("Invalid marine source")
    g=stamp(m["generatedAtUtc"])
    local=dt.datetime.fromisoformat(g).astimezone(dt.timezone(dt.timedelta(hours=-5))).replace(minute=0,second=0,microsecond=0,tzinfo=None).isoformat(timespec="minutes")
    h=m["hourly"]
    i=h["time"].index(local)
    record={"generatedAtUtc":g,"validTimeLocal":local,"latitude":number(m["latitude"]),"longitude":number(m["longitude"])}
    for k in ("wave_height","wave_direction","wave_period","wind_wave_height","swell_wave_height"):
        record[k]=number(h[k][i])
    append("mahahual-pressure-history.json","obsTimeUtc",{"obsTimeUtc":t,"pressureHpa":p,"stationID":w["stationID"]},"station_observation")
    append("mahahual-marine-history.json","generatedAtUtc",record,"model_estimate_not_observation")
if __name__=="__main__": main()
