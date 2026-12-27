"""Public, read-only production checks. No credentials or response bodies are printed."""
import json,re,urllib.error,urllib.request,urllib.parse
ORIGIN="https://symbrel.com"
# Public OAuth issuer is advertised in resource metadata; project ownership was verified.
ISSUER_HOST="vububuejonvrirolwiop.supabase.co"
class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs): return None
opener=urllib.request.build_opener(NoRedirect())
def send(path, method="GET", body=None, token=None, *, discovery=False):
    url=urllib.parse.urljoin(ORIGIN,path)
    if urllib.parse.urlsplit(url).netloc not in ({"symbrel.com",ISSUER_HOST} if discovery else {"symbrel.com"}) or not url.startswith("https://"):
        raise AssertionError("Unexpected origin in discovery")
    headers={"Accept":"application/json, text/event-stream"}
    if body is not None: headers["Content-Type"]="application/json"
    if token: headers["Authorization"]="Bearer "+token
    req=urllib.request.Request(url,method=method,headers=headers,data=json.dumps(body).encode() if body is not None else None)
    try: resp=opener.open(req,timeout=15)
    except urllib.error.HTTPError as ex: resp=ex
    with resp:
        return resp.status,resp.headers,resp.read(1024*1024)
def require(cond, label):
    print(label+": "+("PASS" if cond else "FAIL"),flush=True)
    if not cond: raise AssertionError(label)
def main():
    init={"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-11-25","capabilities":{},"clientInfo":{"name":"symbrel-public-probe","version":"0.1.0"}}}
    status,h,_=send("/mcp","POST",init)
    require(status==401,"Unauthenticated MCP initialize rejected")
    challenge=h.get("WWW-Authenticate","")
    metadata=re.search(r'resource_metadata="([^"]+)"',challenge,re.I)
    require(bool(metadata),"OAuth protected resource challenge")
    status,_,raw=send(metadata.group(1))
    require(status==200,"Protected resource metadata available")
    data=json.loads(raw)
    require(data.get("resource")==ORIGIN+"/mcp","OAuth resource matches endpoint")
    issuers=data.get("authorization_servers",[])
    require(bool(issuers),"Authorization issuer advertised")
    issuer=urllib.parse.urlsplit(issuers[0])
    print("Public authorization issuer host:", issuer.hostname, flush=True)
    failures=[]
    for path in ["/runtime/context?project=demo","/runtime/tasks/T-1"]:
        for token in [None,"dhub_"+"x"*43]:
            status,_,_=send(path,token=token)
            label=path.split("?")[0]+(" invalid token" if token else " anonymous")+" rejected"
            print(label+": "+("PASS" if status in (401,403) else "FAIL (HTTP "+str(status)+")"),flush=True)
            if status not in (401,403): failures.append(label)
    require(issuer.scheme=="https" and issuer.netloc in ("symbrel.com",ISSUER_HOST),"Issuer uses verified HTTPS origin")
    host="https://"+issuer.netloc
    paths=["/.well-known/oauth-authorization-server"+issuer.path.rstrip("/"),issuer.path.rstrip("/")+"/.well-known/oauth-authorization-server",issuer.path.rstrip("/")+"/.well-known/openid-configuration"]
    auth=None
    for path in dict.fromkeys(paths):
        status,_,raw=send(host+path,discovery=True)
        if status==200:
            candidate=json.loads(raw)
            if candidate.get("issuer")==issuers[0]:
                auth=candidate
                break
    require(auth is not None,"Authorization server metadata available and issuer matches")
    require("S256" in auth.get("code_challenge_methods_supported",[]),"OAuth PKCE S256 advertised")
    require("authorization_code" in auth.get("grant_types_supported",[]),"Authorization-code grant advertised")
    require(bool(auth.get("registration_endpoint")),"Dynamic client registration advertised")
    require(not failures,"Runtime denied all unauthenticated/invalid-token attempts")
if __name__=="__main__": main()
