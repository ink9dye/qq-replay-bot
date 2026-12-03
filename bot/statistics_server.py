"""本机统计网页服务：不启动观战、QQ或数据库迁移。"""
import argparse,json,os,sys,threading,time
from pathlib import Path
from http.server import BaseHTTPRequestHandler
from contextlib import nullcontext
from .share import ReplayHTTPServer
from .statistics_portal import StatisticsPortal,owner_secret
from .web_perf_metrics import request_metrics,measure



_access_lock=threading.Lock()
_DEVICE_TIMINGS=('devices_upstream_ms','devices_snapshot_wait_ms','devices_sqlite_ms',
    'devices_serialization_ms','devices_response_ms')
_DEVICE_SLOW_MS=2000


class StatisticsHTTPServer(ReplayHTTPServer):
    def server_close(self):
        super().server_close()
        app=getattr(self,'share_app',None)
        if app is not None:
            app.store.close()


def _visitor_ip(handler):
    for name in ('CF-Connecting-IP','True-Client-IP','X-Real-IP'):
        value=(handler.headers.get(name) or '').strip()
        if value:return value[:64]
    forwarded=(handler.headers.get('X-Forwarded-For') or '').strip()
    if forwarded:return forwarded.split(',',1)[0].strip()[:64]
    return (handler.client_address[0] if handler.client_address else '')[:64]


def _safe_path(path):
    raw=str(path or '').split('?',1)[0]
    if raw.startswith('/s/'):return '/s/<redacted>'
    if raw.startswith('/stats/'):return '/stats/<redacted>'
    return raw[:300]


def _log_access(handler,portal,status,kind,metrics=None):
    raw=str(handler.path or '').split('?',1)[0]
    if raw in ('/health','/favicon.ico'):
        return
    try:
        record=dict(at=time.strftime('%Y-%m-%dT%H:%M:%S%z'),ip=_visitor_ip(handler),
                    method=handler.command,path=_safe_path(handler.path),status=int(status),
                    kind=str(kind or '')[:80],country=(handler.headers.get('CF-IPCountry') or '')[:8],
                    ua=(handler.headers.get('User-Agent') or '')[:300],
                    ref=(handler.headers.get('Referer') or '')[:300])
        if metrics is not None:record.update(metrics)
        log=portal.database.parent/'logs'/'web-access.jsonl'
        line=json.dumps(record,ensure_ascii=False,separators=(',',':'))+'\n'
        with _access_lock:
            log.parent.mkdir(parents=True,exist_ok=True)
            with log.open('a',encoding='utf-8') as handle:
                handle.write(line)
    except OSError:
        pass


def make_handler(portal, share_app=None):
    from .precompute_state import foreground_activity
    from .share import make_handler as share_handler
    base = share_handler(share_app) if share_app is not None else BaseHTTPRequestHandler
    class Handler(base):
        protocol_version='HTTP/1.1'
        def _compress(self,kind,body,headers):
            """P11：文本/JSON 响应按需 gzip（>1KB 且客户端接受），不改任何统计口径。"""
            if not isinstance(body,bytes) or len(body)<1024:return body,headers
            if not (kind.startswith('text/') or kind.startswith('application/json')):return body,headers
            if 'gzip' not in (self.headers.get('Accept-Encoding','')or'').lower():return body,headers
            import gzip
            result=dict(headers);result['Content-Encoding']='gzip';result['Vary']='Accept-Encoding'
            return gzip.compress(body,6),result
        def _log_error(self,exc):
            import traceback
            try:
                log=portal.database.parent/'logs'/'web-errors.log'
                log.parent.mkdir(parents=True,exist_ok=True)
                with log.open('a',encoding='utf-8') as handle:
                    handle.write(time.strftime('%Y-%m-%dT%H:%M:%S')+'\t'+traceback.format_exc()+'\n')
            except OSError:pass
        def do_GET(self):
            with foreground_activity(enabled=self.path != '/health'), request_metrics() as metrics:
                started=time.perf_counter()
                self._perf_status=500
                self._perf_kind=''
                self._perf_complete=False
                try:
                    return self._do_GET()
                finally:
                    if self.path.split('?',1)[0].startswith('/statistics/api/'):
                        metrics['elapsed_ms']=round((time.perf_counter()-started)*1000,3)
                        metrics['response_complete']=self._perf_complete
                        if self.path.split('?',1)[0]=='/statistics/api/devices' and metrics['elapsed_ms']>_DEVICE_SLOW_MS:
                            for key in _DEVICE_TIMINGS:
                                metrics.setdefault(key,0)
                        else:
                            for key in _DEVICE_TIMINGS:
                                metrics.pop(key,None)
                        _log_access(self,portal,self._perf_status,self._perf_kind,metrics)
        def _do_GET(self):
            if share_app is not None and self.path.split('?',1)[0].startswith('/s/'):
                return super().do_GET()
            try:
                if self.path=='/health':
                    result=portal._reply(200,json.dumps(dict(service='qq-statistics-web',status='running',pid=os.getpid(),
                        read_only_queries=True,starts_watch=False,version=3,features=['roster','groups','investment','cards','matrix','local_card_library','current_player_investment','build_detail','inferred_side'])),'application/json; charset=utf-8')
                elif self.path.split('?',1)[0].startswith('/statistics'):
                    with measure('route_ms'):
                        result=portal.route(self.path,self.headers,self.client_address[0])
                else:result=portal._reply(404,'找不到此统计页面。')
            except Exception as exc:
                self._log_error(exc)
                result=portal._reply(500,'服务器内部错误，请稍后重试。')
            status,kind,body,headers=result
            self._perf_status=status;self._perf_kind=kind
            from .web_perf_metrics import _current
            metrics=_current.get()
            if metrics is not None:
                state=headers.get('X-Statistics-State')
                metrics['response_state']=state if state in ('precomputed','cached','stale','refreshing') else 'unknown'
            device_request=self.path.split('?',1)[0]=='/statistics/api/devices'
            response_timer=measure('devices_response_ms') if device_request else nullcontext()
            with response_timer:
                body,headers=self._compress(kind,body,headers)
                self.send_response(status);self.send_header('Content-Type',kind);self.send_header('Content-Length',str(len(body)))
                for key,value in headers.items():self.send_header(key,value)
                self.end_headers();self.wfile.write(body)
            self._perf_complete=True
            if not self.path.split('?',1)[0].startswith('/statistics/api/'):
                _log_access(self,portal,status,kind)
        def log_message(self,*args):pass
        def do_POST(self):
            with foreground_activity(enabled=self.path != '/health'), request_metrics() as metrics:
                started=time.perf_counter()
                self._perf_status=500
                self._perf_kind=''
                self._perf_complete=False
                try:
                    return self._do_POST()
                finally:
                    if self.path.split('?',1)[0].startswith('/statistics/api/'):
                        metrics['elapsed_ms']=round((time.perf_counter()-started)*1000,3)
                        metrics['response_complete']=self._perf_complete
                        _log_access(self,portal,self._perf_status,self._perf_kind,metrics)
        def _do_POST(self):
            self.close_connection=True
            try:
                length=int(self.headers.get('Content-Length','0'))
                if not 0<length<=65536:raise ValueError()
                with measure('route_ms'):
                    result=portal.post(self.path,self.headers,self.client_address[0],self.rfile.read(length))
            except ValueError:result=portal._reply(400,'请求内容无效。')
            except Exception as exc:
                self._log_error(exc)
                try:result=portal._reply(500,'服务器内部错误，请稍后重试。')
                except Exception:result=portal._reply(500,'服务器内部错误。')
            status,kind,body,headers=result
            self._perf_status=status;self._perf_kind=kind
            from .web_perf_metrics import _current
            metrics=_current.get()
            if metrics is not None:
                state=headers.get('X-Statistics-State')
                metrics['response_state']=state if state in ('precomputed','cached','stale','refreshing') else 'unknown'
            body,headers=self._compress(kind,body,headers)
            self.send_response(status)
            self.send_header('Content-Type',kind);self.send_header('Content-Length',str(len(body)))
            for key,value in headers.items():self.send_header(key,value)
            self.end_headers();self.wfile.write(body)
            self._perf_complete=True
            if not self.path.split('?',1)[0].startswith('/statistics/api/'):
                _log_access(self,portal,status,kind)
    return Handler


def create_server(root,port=8788):
    root=Path(root).resolve();cfg=json.loads((root/'config.json').read_text(encoding='utf-8-sig'))
    from .statistics_quality import enable as enable_quality_filter
    quality=(cfg.get('statistics') or {}).get('quality_filter') or {}
    enable_quality_filter(bool(quality.get('enabled')))
    data=Path(cfg.get('data_dir') or root/'data');replays=Path(cfg.get('replay_dir') or data/'replays')
    if not (data/'bot.sqlite3').is_file():raise ValueError('statistics_database_missing')
    portal=StatisticsPortal(data/'bot.sqlite3',replays,time.time,owner_secret(data/'statistics-owner.key'),background=True)
    from .device_dashboard import DeviceDashboard
    remote=cfg.get('remote') or (cfg.get('watch') or {}).get('remote') or {}
    portal.device_dashboard=DeviceDashboard(data/'bot.sqlite3',replays,str(remote.get('token') or ''))
    from .share import ShareApp
    from .store import Store
    share_app=ShareApp(Store(data/'bot.sqlite3',readonly=True,migrate=False),replays,time.time)
    server=StatisticsHTTPServer(('127.0.0.1',port),make_handler(portal,share_app))
    server.portal=portal
    server.share_app=share_app
    return server


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--root',type=Path,default=Path(__file__).resolve().parents[1]);parser.add_argument('--port',type=int,default=8788)
    args=parser.parse_args()
    try:
        server=create_server(args.root,args.port)
        def _warm():
            time.sleep(5)
            server.portal._roster_reply()
        threading.Thread(target=_warm,daemon=True).start()
        def _roster_keepwarm():
            # Best-effort warmup yields to requested work. QueryRefresh also applies
            # a per-key age/duration gate, so polling here never forces a rebuild.
            while True:
                time.sleep(60)
                try:
                    server.portal.keep_roster_warm()
                except Exception:
                    pass
        threading.Thread(target=_roster_keepwarm,daemon=True).start()
        # Side inference 不再在 web 进程内跑：side-inference.json 已达 171 MB，
        # 每次整份 load 会把匿名内存推到 ~480 MB 并触发 MemoryHigh 重拉。
        # 同一批次由 side-inference.timer（独立 oneshot，带内存门槛）继续执行。
        from .draw_analysis_worker import start_worker
        analysis_stop=start_worker(args.root)
        try:server.serve_forever()
        finally:
            analysis_stop.set()
            server.server_close()
        return 0
    except (OSError,ValueError):
        print('本机统计网页未能启动：端口不可用、资料缺失或入口文件异常。',file=sys.stderr)
        return 1


if __name__=='__main__':raise SystemExit(main())
