"""Loopback-only HTTP interface for one trusted local operator, not remote hosting."""
import argparse
import errno
import fcntl
import json
from pathlib import Path
import re
import secrets
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit,parse_qs

from ..core import WorkflowError
from .service import BrowserService

ASSETS=Path(__file__).parent/'static'
MAX_BODY=24*1024*1024


class SceneServerRunning(BlockingIOError):
    """The scene lock belongs to another server process."""


class LocalServer(ThreadingHTTPServer):
    daemon_threads=True
    def __init__(self, address, service):
        if address[0]!='127.0.0.1':raise ValueError('Only IPv4 loopback is supported')
        self.service=service;self.csrf=secrets.token_hex(32);self.access=secrets.token_hex(32)
        self.operator_lock=(service.root/'.server.lock').open('a')
        try:
            try:
                fcntl.flock(self.operator_lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
            except BlockingIOError as error:
                raise SceneServerRunning('The scene already has a server') from error
            super().__init__(address, Handler)
        except BaseException:
            self.operator_lock.close()
            raise
        self.origin='http://127.0.0.1:'+str(self.server_port)

    def server_close(self):
        super().server_close()
        self.operator_lock.close()


class Handler(BaseHTTPRequestHandler):
    def setup(self):
        super().setup();self.connection.settimeout(15)

    def log_message(self,*args):pass  # Never log task text, credentials or uploads.

    def send(self,status,data,kind='application/json; charset=utf-8',download=False):
        if not isinstance(data,bytes):data=json.dumps(data,ensure_ascii=False).encode()
        self.send_response(status)
        for k,v in {'Content-Type':kind,'Content-Length':str(len(data)),'Cache-Control':'no-store',
                    'X-Content-Type-Options':'nosniff','X-Frame-Options':'DENY',
                    'Referrer-Policy':'no-referrer',
                    'Content-Security-Policy':"default-src 'none'; script-src 'self'; style-src 'self'; img-src 'self'; connect-src 'self'; base-uri 'none'; form-action 'self'; frame-ancestors 'none'"}.items():
            self.send_header(k,v)
        if download:self.send_header('Content-Disposition','attachment; filename="agent-lab-result.zip"')
        self.end_headers()
        try:self.wfile.write(data)
        except (BrokenPipeError,ConnectionResetError):pass

    def checked(self, api=False, write=False):
        expected='127.0.0.1:'+str(self.server.server_port)
        if self.headers.get('Host')!=expected:raise PermissionError('Untrusted host')
        origin=self.headers.get('Origin')
        if (write and origin!=self.server.origin) or (origin and origin!=self.server.origin):
            raise PermissionError('Only the local platform page may send requests')
        if api and not secrets.compare_digest(self.headers.get('X-Agent-Lab',''),self.server.csrf):
            raise PermissionError('Reload the local platform page')
        if api and not secrets.compare_digest(self.headers.get('Authorization',''),'Bearer '+self.server.access):
            raise PermissionError('请从本机“打开网页平台”入口进入；当前页面没有有效访问钥匙')

    def do_OPTIONS(self):self.send(403,{'error':'Cross-origin access is disabled'})

    def do_GET(self):
        try:
            path=urlsplit(self.path).path;q=parse_qs(urlsplit(self.path).query)
            self.checked(api=path.startswith('/api/'))
            if path in {'/','/app.js','/style.css'} or re.fullmatch('/icons/[a-z-]+.svg',path):
                file=ASSETS/('index.html' if path=='/' else path[1:])
                raw=file.read_bytes()
                if path=='/':raw=raw.replace(b'__CSRF__',self.server.csrf.encode())
                kind='text/html; charset=utf-8' if path=='/' else ('text/javascript; charset=utf-8' if path.endswith('.js') else
                    ('image/svg+xml' if path.endswith('.svg') else 'text/css; charset=utf-8'))
                return self.send(200,raw,kind)
            service=self.server.service
            if path=='/api/sessions':return self.send(200,{'sessions':service.sessions(),'read_only':service.read_only})
            if path=='/api/view':return self.send(200,service.view(q.get('id',[''])[0],q.get('case',[None])[0]))
            if path=='/api/file':return self.send(200,service.read(q.get('id',[''])[0],q.get('case',[None])[0],
                                                                q.get('task',[''])[0],q.get('path',[''])[0]))
            if path=='/api/download':
                identifier=q.get('export',[''])[0]
                if not re.fullmatch('[a-f0-9]{32}',identifier):raise WorkflowError('Unknown export')
                file=service.root/'downloads'/(identifier+'.zip')
                if file.is_symlink():raise WorkflowError('Unknown export')
                return self.send(200,file.read_bytes(),'application/zip',True)
            if re.fullmatch('/result/[a-f0-9]{32}',path):
                # A per-export, unguessable read capability; never a global API key.
                file=service.root/'downloads'/(path.rsplit('/',1)[1]+'.zip')
                if file.is_symlink():raise WorkflowError('Unknown export')
                return self.send(200,file.read_bytes(),'application/zip',True)
            self.send(404,{'error':'Unknown page'})
        except PermissionError as error:self.send(403,{'error':str(error)})
        except (WorkflowError,ValueError,KeyError,OSError):self.send(400,{'error':'Unable to read this local resource; reload and inspect the session'})

    def do_POST(self):
        try:
            self.checked(api=True,write=True)
            if self.headers.get('Content-Type')!='application/json':raise WorkflowError('JSON is required')
            size=int(self.headers.get('Content-Length','0'))
            if not 0<size<=MAX_BODY:raise WorkflowError('Upload exceeds the request limit')
            raw=self.rfile.read(size)
            if len(raw)!=size:raise WorkflowError('Incomplete request')
            def unique(pairs):
                d={}
                for k,v in pairs:
                    if k in d:raise ValueError('Duplicate JSON key')
                    d[k]=v
                return d
            data=json.loads(raw,object_pairs_hook=unique)
            if not isinstance(data,dict):raise WorkflowError('A JSON object is required')
            path=urlsplit(self.path).path;service=self.server.service
            if path=='/api/create':return self.send(201,service.create(data))
            if path=='/api/action':return self.send(202,service.mutate(data.get('id'),data))
            self.send(404,{'error':'Unknown action'})
        except PermissionError as error:self.send(403,{'error':str(error)})
        except (WorkflowError,ValueError,KeyError,TypeError,OSError) as error:
            from ..queries import redact
            self.send(400,{'error':str(redact(str(error)))})


def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root',type=Path,default=Path('runs/web-local'))
    p.add_argument('--settings',type=Path,help='Local model settings; unavailable settings allow inspection/export only')
    p.add_argument('--inspect-only',action='store_true',help='Inspect and export saved tasks without model settings or task decisions')
    p.add_argument('--port',type=int,default=8766)
    p.add_argument('--attempts',type=int,default=256)
    p.add_argument('--seconds',type=int,default=14400)
    p.add_argument('--operator-note',default='')
    p.add_argument('--open-browser',action='store_true',help='Open the local page after starting')
    a=p.parse_args(argv)
    if not 0 <= a.port <= 65535:
        p.error('--port must be between 0 and 65535')
    from scripts.classroom import settings
    config=None
    if not a.inspect_only:
        try:config=settings(a.settings or a.root/'settings.json')
        except (OSError,ValueError,TypeError,KeyError):
            print('本机模型设置未配置或无法读取；本次仅查看与导出，已停用运行和任务决定。',flush=True)
    try:
        service=BrowserService(a.root,config,attempts=a.attempts,seconds=a.seconds,operator_note=a.operator_note)
    except OSError:
        p.exit(1,'无法打开现场目录，请检查 --root 指向的路径和目录权限。\n')
    try:server=LocalServer(('127.0.0.1',a.port),service)
    except SceneServerRunning:
        try:
            saved=json.loads((service.root/'.browser-access.json').read_text())
            entry=saved['url']
        except (OSError,ValueError,KeyError,TypeError):
            p.exit(1,'该现场的服务已在运行，但入口记录不可用。请保留原服务窗口，使用原网页入口。\n')
        if saved.get('read_only') is not service.read_only:
            p.exit(1,'该现场已有不同模式的服务，未切换或重启。请先停止原服务，再重新打开所需入口；任务记录保留。\n')
        if a.open_browser and isinstance(entry,str) and re.fullmatch(re.escape('http://127.0.0.1:'+str(a.port)+'/#key=')+'[a-f0-9]{64}',entry):
            import webbrowser
            webbrowser.open(entry)
            return
        p.exit(1,'该现场的网页服务已在运行，请使用原入口。\n')
    except OSError as error:
        if error.errno == errno.EADDRINUSE:
            p.exit(1,'本机端口已被占用，请关闭占用端口的服务或选择另一个 --port。\n')
        if error.errno in (errno.EACCES,errno.EPERM):
            p.exit(1,'系统拒绝打开现场锁或绑定本机端口，请检查目录权限和本机运行限制。\n')
        p.exit(1,f'无法启动本机网页服务（errno {error.errno}）。\n')
    from scripts.classroom import write
    try:
        entry=server.origin+'/#key='+server.access
        try:
            write(service.root/'.browser-access.json',{'url':entry,'read_only':service.read_only})
        except OSError:
            p.exit(1,'无法保存本机网页入口，请检查现场目录的写入权限。\n')
        print('Agent Lab · '+server.origin,flush=True)
        print(('仅查看与导出；不会调用模型或修改任务决定。' if service.read_only else '运行模式；创建任务不调用模型。')+
              '仅限本机。按 Ctrl+C 停止服务，任务记录保留。',flush=True)
        if a.open_browser:
            import webbrowser
            webbrowser.open(entry)
        server.serve_forever()
    except KeyboardInterrupt:pass
    finally:server.server_close()


if __name__=='__main__':main()
