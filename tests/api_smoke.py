"""Run against a disposable Stockroom instance. Never point at real inventory."""
import json, os, urllib.request, urllib.error, uuid

BASE = os.environ.get("STOCKROOM_TEST_URL", "http://localhost:5080")
def request(method, path, data=None, expected=200):
    body = None if data is None else json.dumps(data).encode()
    req = urllib.request.Request(BASE + path, data=body, method=method,
        headers={"Content-Type": "application/json", "Accept": "application/json, application/problem+json"})
    try:
        res = urllib.request.urlopen(req, timeout=10)
    except urllib.error.HTTPError as e:
        res = e
    with res:
        raw = res.read()
        assert res.status == expected, (method, path, res.status, expected, raw)
        print(method, path, res.status, flush=True)
        return json.loads(raw) if raw else None, dict(res.headers)

def main():
    prefix = "T-" + uuid.uuid4().hex[:10]
    payload = dict(code=prefix, name="Keyboard Mechanical", price=750000, stock=12, isActive=True)
    created = []
    try:
        request("GET", "/api/products")
        p, headers = request("POST", "/api/products", payload, 201)
        pid = p["id"]
        created.append(pid)
        assert headers.get("Location", headers.get("location", "")).endswith("/api/products/" + str(pid))
        path = f"/api/products/{pid}"
        fetched, _ = request("GET", path)
        assert fetched["price"] == payload["price"] and fetched["stock"] == 12
        request("POST", "/api/products", dict(payload, code=prefix.lower()), 409)
        for invalid in [dict(payload, code=""),dict(payload, code="X"*21),dict(payload,name=" "*5),
                        dict(payload,name="X"*101),dict(payload,price=0),dict(payload,price=-1),dict(payload,stock=-1),
                        dict(payload,stock=1.5),{k:v for k,v in payload.items() if k!="price"},
                        {k:v for k,v in payload.items() if k!="stock"}]:
            err,_ = request("POST", "/api/products", invalid, 400)
            assert err.get("errors")
        p2,_ = request("POST", "/api/products", dict(payload,code=prefix+"B"), 201)
        created.append(p2["id"])
        request("PUT", path, dict(payload,code=prefix+"B"), 409)
        request("PUT", path, dict(payload,stock=-3), 400)
        request("PUT", path, dict(payload,stock=5,isActive=False), 204)
        updated,_ = request("GET", path)
        assert updated["stock"] == 5 and updated["isActive"] is False
        rows,_ = request("GET", "/api/products")
        assert any(row["id"] == pid for row in rows)
        request("DELETE", path, expected=204)
        created.remove(pid)
        for method in ["GET","PUT","DELETE"]:
            err,_ = request(method,path,payload if method=="PUT" else None,404)
            assert err["status"] == 404
        print("All CRUD, validation and conflict assertions passed.")
    finally:
        for pid in created:
            request("DELETE", f"/api/products/{pid}", expected=204)

if __name__ == "__main__":
    main()
