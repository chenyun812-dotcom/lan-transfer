#!/usr/bin/env python3
"""局域网文件传输工具 - 纯Python零依赖"""

import http.server
import socketserver
import os
import urllib.parse
import json
import cgi
from pathlib import Path

PORT = int(os.getenv("PORT", "7788"))
SHARE = Path(os.getenv("SHARE_DIR", "./shared")).resolve()
TOKEN = os.getenv("TOKEN", "123456")

SHARE.mkdir(exist_ok=True)


def get_html():
    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>局域网文件传输</title>
<style>
*{{margin:0;padding:0;box-sizing:border-box}}
body{{font-family:-apple-system,sans-serif;background:#f0f2f5;padding:15px}}
.box{{max-width:600px;margin:20px auto;background:#fff;padding:20px;border-radius:12px;box-shadow:0 2px 10px rgba(0,0,0,.1)}}
h1{{text-align:center;margin-bottom:10px;font-size:22px}}
.info{{text-align:center;color:#666;margin-bottom:15px;font-size:14px}}
input[type=file]{{width:100%;padding:10px;border:1px dashed #ddd;border-radius:8px;margin-bottom:10px}}
button{{width:100%;padding:12px;background:#4a90d9;color:#fff;border:none;border-radius:8px;font-size:16px;cursor:pointer}}
button:hover{{background:#357abd}}
.file{{display:flex;justify-content:space-between;align-items:center;padding:10px 0;border-bottom:1px solid #eee}}
.file:last-child{{border:none}}
.file-name{{word-break:break-all;flex:1;margin-right:10px}}
a{{color:#4a90d9;text-decoration:none;white-space:nowrap}}
.empty{{text-align:center;color:#999;padding:20px}}
</style>
</head>
<body>
<div class="box">
<h1>📁 局域网文件传输</h1>
<p class="info">口令: <b>{TOKEN}</b> | 共享目录: {SHARE.name}</p>
<input type="file" id="f" multiple>
<button onclick="upload()">⬆ 上传文件</button>
<div id="list" style="margin-top:15px"></div>
</div>
<script>
function upload(){{
  const f=document.getElementById('f');
  for(let file of f.files){{
    let fd=new FormData();fd.append('file',file);
    fetch('/upload',{{method:'POST',body:fd}}).then(()=>{{f.value='';load();}});
  }}
}}
function load(){{
  fetch('/list').then(r=>r.json()).then(d=>{{
    document.getElementById('list').innerHTML=d.length?d.map(f=>'<div class="file"><span class="file-name">📄 '+f+'</span><a href="/download/'+encodeURIComponent(f)+'">下载</a></div>').join(''):'<p class="empty">暂无文件</p>';
  }});
}}
load();
</script>
</body>
</html>"""


class Handler(http.server.SimpleHTTPRequestHandler):
    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        if parsed.path == "/" or parsed.path == "/index.html":
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write(get_html().encode("utf-8"))
        elif parsed.path == "/list":
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            files = sorted([f.name for f in SHARE.iterdir() if f.is_file()])
            self.wfile.write(json.dumps(files, ensure_ascii=False).encode())
        elif parsed.path.startswith("/download/"):
            name = urllib.parse.unquote(parsed.path.split("/download/")[1])
            file = SHARE / name
            if file.exists() and file.is_file():
                self.send_response(200)
                self.send_header("Content-Type", "application/octet-stream")
                self.send_header("Content-Disposition", f"attachment; filename*=UTF-8''{urllib.parse.quote(name)}")
                self.end_headers()
                self.wfile.write(file.read_bytes())
            else:
                self.send_error(404)
        else:
            self.send_error(404)

    def do_POST(self):
        if self.path == "/upload":
            form = cgi.FieldStorage(fp=self.rfile, headers=self.headers, environ={"REQUEST_METHOD": "POST"})
            for key in form.keys():
                item = form[key]
                if hasattr(item, "filename") and item.filename:
                    name = item.filename
                    target = SHARE / name
                    i = 1
                    while target.exists():
                        stem = Path(name).stem
                        suffix = Path(name).suffix
                        target = SHARE / f"{stem}({i}){suffix}"
                        i += 1
                    target.write_bytes(item.file.read())
            self.send_response(200)
            self.send_header("Content-Type", "text/plain")
            self.end_headers()
            self.wfile.write(b"ok")
        else:
            self.send_error(404)

    def log_message(self, format, *args):
        pass


if __name__ == "__main__":
    print(f"\n  ✅ 局域网文件传输已启动")
    print(f"  📁 共享目录: {SHARE}")
    print(f"  🔑 口令: {TOKEN}")
    print(f"  🌐 地址: http://localhost:{PORT}")
    print(f"  📱 手机访问: http://你的IP:{PORT}\n")
    with socketserver.TCPServer(("0.0.0.0", PORT), Handler) as httpd:
        httpd.serve_forever()
