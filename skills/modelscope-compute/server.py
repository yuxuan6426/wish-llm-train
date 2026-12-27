"""Local MCP stdio server. No browser, background scheduler or stored token."""
import json, os, re, sys, urllib.request, urllib.parse, urllib.error

class Denied(Exception):
    pass

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None

def secret():
    k = os.getenv("MODELSCOPE_API_TOKEN")
    if not k and sys.platform == "win32":
        import winreg
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, "Environment") as h:
            k = winreg.QueryValueEx(h, "MODELSCOPE_API_TOKEN")[0]
    if not k or not k.strip():
        raise Denied("missing MODELSCOPE_API_TOKEN")
    return k.strip()

def api(path, post=False, **query):
    url = "https://modelscope.cn/openapi/v1/" + path
    if query:
        url += "?" + urllib.parse.urlencode(query)
    req = urllib.request.Request(url, headers={"Authorization": "Bearer " + secret()},
                                 method="POST" if post else "GET")
    with urllib.request.build_opener(NoRedirect).open(req, timeout=35) as r:
        result = json.load(r)
    if not result.get("success"):
        raise Denied("API rejected request; check status before retrying")
    return result.get("data") or {}

def free_gpu(row):
    name = row.get("name", "")
    gpu = str(row.get("gpu_type") or "").lower()
    return (row.get("resource_type") == "free" and bool(name)
            and row.get("has_stock") is not False and row.get("stock") != 0
            and not name.lower().startswith("paid/")
            and (bool(re.search(r"(^|[/_-])x?gpu($|[/_-])", name.lower()))
                 or gpu not in ("", "none", "null", "cpu", "-", "0", "false"))
            and all(row.get(k) in (None, 0, "0", "0.00") for k in ("cost","price","hour_price","cost_after_discount","original_cost")))

def invoke(tool, args):
    owner = api("users/me")["username"]
    if tool == "gpu_check":
        rows = api("studios/hardware")["hardware"]
        mine = api("studios", owner=owner, hardware_type="xGPU", page_number=1, page_size=10)
        return {"free_hardware":[r["name"] for r in rows if r.get("resource_type")=="free"],
                "free_gpu":[r["name"] for r in rows if free_gpu(r)],
                "owned_xgpu_count":mine.get("total_count"),
                "scope":"Studios only. Notebook quota and launch are separate."}
    repo = args.get("repo","")
    if not re.fullmatch(r"[a-zA-Z0-9_-]{1,96}",repo):
        raise Denied("invalid repo")
    path = "studios/" + urllib.parse.quote(owner,safe="") + "/" + repo
    d = api(path)
    if d.get("private") is not True or d.get("repo_name") != repo:
        raise Denied("only your private Studio is allowed")
    status = {k:d.get(k) for k in ("repo_name","status","hardware","sdk_type")}
    if tool == "studio_status":
        return status
    if tool == "studio_logs":
        lines = api(path+"/logs/run",page_num=1,page_size=100)["logs"]
        # Never relay arbitrary log text, secrets or instructions to the model.
        status["results"] = re.findall(r'(?:MS_(?:CPU|GPU)_RESULT|MSJOB[a-f0-9]{16})=-?[0-9.]+',str(lines))[-10:]
        return status
    if tool == "gpu_start":
        rows = api("studios/hardware", studio=owner+"/"+repo,sdk_type=d["sdk_type"])["hardware"]
        if not any(free_gpu(r) and r["name"]==d["hardware"] for r in rows):
            raise Denied("no matching free GPU; no deployment, no CPU or paid fallback")
        if d["status"] not in ("Stopped","Initialized"):
            raise Denied("not in a startable state")
    if repo != os.getenv("MS_GPU_STUDIO") or args.get("confirm") is not True:
        raise Denied("set MS_GPU_STUDIO to this private repo and explicitly confirm")
    op = {"gpu_start":"deploy","studio_stop":"stop"}[tool]
    api(path+"/"+op,post=True)
    return {"submitted":op,"verify":"poll studio_status; Running alone is not GPU proof"}

desc = {"gpu_check":"Read free Studio hardware and owned xGPU count",
        "studio_status":"Check own private Studio",
        "studio_logs":"Read numeric MS_GPU_RESULT or MS_CPU_RESULT markers only",
        "gpu_start":"Deploy a preconfigured private free GPU Studio; explicit confirmation required",
        "studio_stop":"Stop the configured private Studio; explicit confirmation required"}
def schema(name):
    props = {} if name=="gpu_check" else {"repo":{"type":"string"}}
    if name in ("gpu_start","studio_stop"):
        props["confirm"]={"type":"boolean"}
    return {"name":name,"description":desc[name],"inputSchema":{"type":"object",
            "properties":props,"required":list(props),"additionalProperties":False}}

def dispatch(method,p):
    if method=="initialize":
        versions=["2025-11-25","2025-06-18","2025-03-26","2024-11-05"]
        v=p.get("protocolVersion")
        return {"protocolVersion":v if v in versions else versions[1],
                "capabilities":{"tools":{}},"serverInfo":{"name":"modelscope-gpu","version":"0.1.0"}}
    if method=="ping":return {}
    if method=="tools/list":return {"tools":[schema(n) for n in desc]}
    if method!="tools/call":raise KeyError()
    name=p.get("name")
    if name not in desc:raise KeyError()
    error=True
    try:
        args=p.get("arguments",{})
        if set(args)!=set(schema(name)["inputSchema"]["properties"]):
            raise Denied("invalid arguments")
        msg=json.dumps(invoke(name,args),ensure_ascii=False)
        error=False
    except Denied as e:msg=str(e)
    except urllib.error.HTTPError as e:msg="HTTP "+str(e.code)
    except Exception as e:msg=type(e).__name__+"; verify status before retrying"
    return {"isError":error,"content":[{"type":"text","text":msg}]}

if __name__=="__main__":
    for line in sys.stdin.buffer:
        reply={"jsonrpc":"2.0","id":None}
        try:
            req=json.loads(line)
            if "id" not in req:continue
            reply["id"]=req["id"]
            reply["result"]=dispatch(req["method"],req.get("params",{}))
        except KeyError:reply["error"]={"code":-32601,"message":"Unknown method or tool"}
        except Exception:reply["error"]={"code":-32600,"message":"Invalid request"}
        print(json.dumps(reply),flush=True)
