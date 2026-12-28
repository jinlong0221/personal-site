#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
serve_gzip.py — 带 gzip 压缩的本地静态服务器（给 Lighthouse / 性能实测用）

为什么需要：
  `python3 -m http.server` 不压缩。拿它给 Lighthouse 测，审计里会冒出
  「Enable text compression（可为文本资源节省 1650ms）」，那是**假数据** ——
  真实部署（GitHub Pages）本来就开着 gzip/brotli，线上并没有这个问题。
  更糟的是：compression 一项会连带把 FCP/LCP 拉高，
  让人以为站点变慢了，其实只是本地服务器少压了一道。

  这个服务器按 Content-Type 决定是否压缩，并按路径的后缀自动挑
  可压缩的类型（html/css/js/json/svg/xml/txt）。

用法：
  python3 scripts/serve_gzip.py public 8099
"""
import gzip
import io
import os
import sys
import http.server
import socketserver

COMPRESSIBLE = {
    ".html": "text/html; charset=utf-8",
    ".htm": "text/html; charset=utf-8",
    ".css": "text/css; charset=utf-8",
    ".js": "application/javascript; charset=utf-8",
    ".mjs": "application/javascript; charset=utf-8",
    ".json": "application/json; charset=utf-8",
    ".svg": "image/svg+xml",
    ".xml": "application/xml; charset=utf-8",
    ".txt": "text/plain; charset=utf-8",
    ".map": "application/json; charset=utf-8",
    ".webmanifest": "application/manifest+json",
}

MIME = {
    ".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg",
    ".gif": "image/gif", ".webp": "image/webp", ".avif": "image/avif",
    ".ico": "image/x-icon", ".woff": "font/woff", ".woff2": "font/woff2",
    ".ttf": "font/ttf", ".mp4": "video/mp4", ".webm": "video/webm",
    ".pdf": "application/pdf", ".zip": "application/zip",
}


class Handler(http.server.SimpleHTTPRequestHandler):
    # 用 directory= 而不是 os.chdir()：
    # `hugo --gc` 重建产物时是**删掉整个 public/ 再重新创建**，
    # 一旦靠 chdir 进入，进程的工作目录就还指着那个已被删除的 inode ——
    # 服务器会一直发旧文件（实测：改完 CSS 重建后，浏览器拿到的仍是旧规则，
    # 排查方向被带偏了很久）。directory= 存的是路径，每次请求都按路径重新解析。
    root = "."

    def __init__(self, *a, **kw):
        super().__init__(*a, directory=self.root, **kw)

    def guess_type(self, path):
        ext = os.path.splitext(path)[1].lower()
        if ext in COMPRESSIBLE:
            return COMPRESSIBLE[ext]
        return MIME.get(ext, "application/octet-stream")

    def end_headers(self):
        # 静态资源本身可能已经带 ?v= 版本戳，缓存策略照旧
        self.send_header("Cache-Control", "no-cache")
        super().end_headers()

    def do_GET(self):
        path = self.translate_path(self.path)
        if not os.path.isfile(path):
            self.send_error(404)
            return
        ext = os.path.splitext(path)[1].lower()
        ctype = self.guess_type(path)
        with open(path, "rb") as fh:
            raw = fh.read()
        if ext in COMPRESSIBLE and len(raw) > 1024 and "gzip" in self.headers.get(
                "Accept-Encoding", ""):
            buf = io.BytesIO()
            with gzip.GzipFile(fileobj=buf, mode="wb", compresslevel=6) as gz:
                gz.write(raw)
            data = buf.getvalue()
            self.send_response(200)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Encoding", "gzip")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            if self.command != "HEAD":
                self.wfile.write(data)
            return
        self.send_response(200)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(raw)

    def log_message(self, *a):
        pass


class Server(socketserver.ThreadingTCPServer):
    daemon_threads = True
    allow_reuse_address = True


if __name__ == "__main__":
    root = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else "public")
    port = int(sys.argv[2]) if len(sys.argv) > 2 else 8099
    Handler.root = root
    srv = Server(("127.0.0.1", port), Handler)
    print("gzip 服务器： http://127.0.0.1:%d/  （根目录 %s）" % (port, root))
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
