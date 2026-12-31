"""Local interactive dashboard: Python HTTP backend and HTML/CSS/JS frontend."""
import argparse
import json
import threading
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit

from filters import load_data, defaults, apply_filters, kpis, metric_columns, label, SEASONS, AQI_BANDS
from charts import render_all

ROOT=Path(__file__).resolve().parent
STATIC=ROOT/"static"
DF,AUDIT=load_data()
DEFAULTS=defaults(DF)
METRICS=metric_columns(DF)
PLOT_LOCK=threading.Lock()
def make_payload(options, charts=True):
    df=apply_filters(DF,options)
    metric=options.get("metric",DEFAULTS["metric"])
    if metric not in METRICS:
        raise ValueError("Unknown metric.")
    data={"kpis":kpis(df),"metric":label(metric),"total":len(DF),"empty":df.empty}
    if charts:
        with PLOT_LOCK:
            data["charts"]=render_all(df,metric)
    return data
class Handler(BaseHTTPRequestHandler):
    def send_content(self,content,ctype,status=200,extra=None):
        self.send_response(status);self.send_header("Content-Type",ctype)
        self.send_header("Content-Length",str(len(content)));self.send_header("Cache-Control","no-store")
        for key,value in (extra or {}).items():self.send_header(key,value)
        self.end_headers()
        try:self.wfile.write(content)
        except (BrokenPipeError,ConnectionResetError):pass
    def json_response(self,obj,status=200):
        self.send_content(json.dumps(obj,ensure_ascii=False,allow_nan=False).encode(),"application/json; charset=utf-8",status)
    def do_GET(self):
        path=urlsplit(self.path).path
        if path=="/api/config":
            self.json_response({"defaults":DEFAULTS,"seasons":["All seasons"]+SEASONS,
                "bands":AQI_BANDS+(["Unknown"] if "Unknown" in set(DF.aqi_band) else []),
                "metrics":[{"id":m,"label":label(m)} for m in METRICS],"audit":AUDIT,
                "total":len(DF)})
            return
        names={"/":("index.html","text/html; charset=utf-8"),"/style.css":("style.css","text/css; charset=utf-8"),
            "/dashboard.js":("dashboard.js","application/javascript; charset=utf-8")}
        if path in names:
            name,mime=names[path];self.send_content((STATIC/name).read_bytes(),mime)
        else:self.json_response({"error":"Not found"},404)
    def do_POST(self):
        path=urlsplit(self.path).path
        if path not in ["/api/dashboard","/api/export"]:
            self.json_response({"error":"Not found"},404);return
        try:
            n=int(self.headers.get("Content-Length","0"))
            if not 0<n<=20000:raise ValueError("Invalid request size.")
            options=json.loads(self.rfile.read(n))
            if not isinstance(options,dict):raise ValueError("Expected filter object.")
            if path=="/api/dashboard":
                self.json_response(make_payload(options))
            else:
                df=apply_filters(DF,options)
                self.send_content(df.to_csv(index=False).encode(),"text/csv; charset=utf-8",
                    extra={"Content-Disposition":'attachment; filename="lahore_filtered.csv"'})
        except (ValueError,TypeError,KeyError) as err:
            self.json_response({"error":str(err)},400)
        except Exception as err:
            print(f"Request error: {err!r}",flush=True)
            self.json_response({"error":"Unable to generate this view; try resetting the filters."},500)
def main():
    parser=argparse.ArgumentParser(description="Launch Lahore air-quality dashboard")
    parser.add_argument("--port",type=int,default=8501)
    parser.add_argument("--no-browser",action="store_true")
    args=parser.parse_args()
    server=ThreadingHTTPServer(("127.0.0.1",args.port),Handler)
    url=f"http://127.0.0.1:{args.port}"
    print(f"Dashboard running: {url}\nCtrl+C to stop.",flush=True)
    if not args.no_browser:threading.Timer(0.6,lambda:webbrowser.open(url)).start()
    try:server.serve_forever()
    except KeyboardInterrupt:pass
    finally:server.server_close()
if __name__=="__main__": main()
