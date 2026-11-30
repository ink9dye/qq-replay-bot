# 查询层补丁设计（示意，未应用）

> **归档（2026-11-13 整理）**：本文是当时的结论与执行记录，**不代表现状**；现行口径见 [`../INDEX.md`](../INDEX.md)。

日期：2026-11-06。状态：**补丁设计稿**。本文只描述改法，不修改任何代码、不部署、不重启。
配套：[QUERY_PERF_DESIGN_20261106.md](QUERY_PERF_DESIGN_20261106.md)。

## 〇、先修正一个关键点：全局 `_compute_lock`

设计评审时发现，仅拆闸门**不够**。`QueryCore._cached()` 现在是：

```python
# 现状（示意）
def _cached(self, key, ttl, fn):
    with self._compute_lock:          # 全局锁
        ...
        value = fn()                  # 门户请求最长 8 秒，全程持锁
        ...
```

也就是说，**任何一次缓存未命中都会串行**：build 在算的时候，search 的第一次查询也在等同一把锁，等完再打门户，然后 503。拆轻/重闸门只是让它们进入不同的信号量，最终仍会堵在这把全局锁上。

所以补丁 1 必须是：**把“全局计算锁”改成“按 key 的单飞”**，锁只保护字典，不覆盖网络请求。拆闸门才有意义。

## 一、改动总览

| # | 文件 | 改动 | 风险 |
|---|---|---|---|
| 1 | `bot/query_core.py` | `_cached` 改为按 key 单飞；新增 `PortalBusy`、负缓存；`PortalClient` 识别 busy | 中 |
| 2 | `bot/query_api.py` | 轻/重分流；busy 透传 + `Retry-After`；`_send` 支持响应头 | 低 |
| 3 | `bot/watch_api.py` | 创建轻/重两个信号量，替代单个 `query_gate` | 低 |
| 4 | `bot/query_setup.py`、`watch.py` | 透传闸门配置（`**query_options` 已通，只需加参数） | 低 |
| 5 | `bot/query_precompute.py`（新） | 预计算缓存的读写/校验/清理 | 低 |
| 6 | `tools/precompute_query_cache.py`（新） | 低峰预计算脚本 | 低 |
| 7 | `deploy/systemd/query-precompute.{service,timer}`（新） | 每天 05:30 调度 | 低 |
| 8 | `config.example.json` / 线上 `config.json` | 新增 query 配置项 | 低 |
| 9 | `tests/test_query_*.py` | 单测/并发测试 | 低 |

## 二、补丁 1：`query_core.py` 的单飞与 busy

### 2.1 新异常

```python
# 示意
class PortalBusy(PortalUnavailable):
    def __init__(self, retry_after: int = 3):
        super().__init__("portal_busy")
        self.retry_after = int(retry_after)
```

注意：**不要**让它继承 `PortalUnavailable` 后被旧 `except` 先捕获；`query_api` 必须先 catch `PortalBusy`，再 catch `PortalUnavailable`。

### 2.2 `PortalClient.get_json` 识别门户 busy

```python
# 示意，替换现有 HTTPError 分支
except urllib.error.HTTPError as exc:
    body = b""
    try:
        body = exc.read(4096)
    except OSError:
        pass
    finally:
        exc.close()
    if exc.code == 503 and b'"query_busy"' in body:
        retry = 3
        try:
            retry = int(json.loads(body.decode("utf-8")).get("retry_after") or 3)
        except (ValueError, TypeError, UnicodeError):
            pass
        raise PortalBusy(max(2, min(retry, 5)))
    ...
```

只认 503 + JSON 里的 `query_busy`；nginx 的 HTML 503 仍按 `PortalUnavailable` 处理。

### 2.3 `_cached` 改为按 key 单飞

```python
# 示意
def _cached(self, key, ttl, fn):
    now = self.clock()
    with self._lock:
        neg = self._negative.get(key)
        if neg and now < neg[0]:
            raise PortalBusy(neg[1])
        hit = self._cache.get(key)
        if hit and hit[0] > now:
            self._cache.move_to_end(key)
            return hit[1]
        if key in self._inflight:
            raise PortalBusy(2)      # 同 key 已在算，直接 busy
        self._inflight[key] = now
    try:
        value = fn()                 # 锁外执行，允许不同 key 并行
    except PortalBusy as exc:
        with self._lock:
            self._negative[key] = (self.clock() + 2.5, exc.retry_after)
        raise
    finally:
        with self._lock:
            self._inflight.pop(key, None)
    size = len(json.dumps(value, ensure_ascii=False).encode("utf-8"))
    with self._lock:
        ... 原有 LRU 上限 32 条 / 8MiB ...
    return value
```

- 删除 `_compute_lock` 的使用（可保留空对象以免外部引用，但不再包住 `fn()`）。
- `_inflight`、`_negative` 各自上限 64，LRU 淘汰。
- 不同 key 可并行（受闸门约束）；同 key 并发只允许一个真正请求。
- `_cached` 的调用方不需要改。

### 2.4 重查询接单飞

给 `player_history`、`player_pt`、`player_decks`、`player_replays`、`card_pack` 都加 `_cached`（本来就是），单飞由 `_cached` 统一处理，**无需逐个改**。

## 三、补丁 2：`query_api.py` 分流与响应

### 3.1 `_send` 支持响应头

```python
# 示意
def _send(self, status, payload=None, headers=None):
    ...
    for k, v in (headers or {}).items():
        self.send_header(k, str(v))
    ...
```

### 3.2 轻/重分类

```python
# 示意
_HEAVY_PREFIXES = ("/query-api/player/", "/query-api/card/")
def _is_heavy(path: str) -> bool:
    return path.startswith(_HEAVY_PREFIXES) or path == "/query-api/command"
```

- 轻：status/me/subscriptions/top100/search/charts/pie/login/refresh/logout。
- 重：player/*、card/*、command。

### 3.3 `_query_dispatch`

```python
# 示意
heavy = _is_heavy(parts.path)
gate = self.server.query_heavy_gate if heavy else self.server.query_light_gate
wait = self.server.query_heavy_wait if heavy else self.server.query_light_wait
if not gate.acquire(timeout=wait):
    retry = 3 if heavy else 1
    self._send(429, dict(ok=False, error="query_busy", retry_after=retry),
               headers={"Retry-After": str(retry)})
    return
try:
    try:
        return self._query_post(parts) if post else self._query_get(parts)
    except PortalBusy as exc:
        retry = max(2, min(int(exc.retry_after or 3), 5))
        self._send(503, dict(ok=False, error="query_busy", retry_after=retry),
                   headers={"Retry-After": str(retry)})
    except (ValueError, TypeError, UnicodeError):
        ...
    except (PortalUnavailable, sqlite3.Error, OSError, TimeoutError):
        self._send(503, dict(ok=False, error="query_unavailable"))
finally:
    gate.release()
```

## 四、补丁 3：闸门创建与配置

`watch_api.py` 现状：`httpd.query_gate = threading.BoundedSemaphore(2)`。

```python
# 示意
httpd.query_light_gate = threading.BoundedSemaphore(self.query_light_gate)
httpd.query_heavy_gate = threading.BoundedSemaphore(self.query_heavy_gate)
httpd.query_light_wait = self.query_light_wait
httpd.query_heavy_wait = self.query_heavy_wait
```

`WatchApp.__init__` 增加参数（`watch.py` 通过 `**query_options` 自动传入）：

```python
def __init__(..., writes_enabled=False, light_gate=6, heavy_gate=2,
             light_wait=0.5, heavy_wait=1.5):
    self.query_light_gate = max(1, min(int(light_gate), 32))
    self.query_heavy_gate = max(1, min(int(heavy_gate), 16))
    self.query_light_wait = max(0.0, min(float(light_wait), 5.0))
    self.query_heavy_wait = max(0.0, min(float(heavy_wait), 5.0))
```

`query_setup.build_query` 返回增加：

```python
light_gate=cfg.get("light_gate", 6),
heavy_gate=cfg.get("heavy_gate", 2),
light_wait=cfg.get("light_wait", 0.5),
heavy_wait=cfg.get("heavy_wait", 1.5),
```

`config.example.json` / 线上 `config.json` 的 `query` 段增加同名键，默认 6/2、0.5/1.5。

## 五、补丁 4：磁盘预计算

### 5.1 新模块 `bot/query_precompute.py`

职责：路径、读写、校验、清理；不依赖 QueryCore，脚本和查询层共用。

```python
# 示意
CACHE_VERSION = 1
def cache_path(data_dir, player):
    digest = hashlib.sha256(player.strip().encode("utf-8")).hexdigest()[:32]
    return Path(data_dir) / "query-cache" / "build" / (digest + ".json")

def read(data_dir, player, latest_replay_at):
    path = cache_path(data_dir, player)
    try:
        doc = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return _MISS
    if doc.get("version") != CACHE_VERSION or doc.get("player") != player:
        return _MISS
    if float(doc.get("expires_at") or 0) <= time.time():
        return _MISS
    if float(doc.get("latest_replay_at") or 0) < float(latest_replay_at or 0):
        return _MISS          # 有新录像，跳过旧缓存
    return doc.get("payload", _MISS)

def write(data_dir, player, payload, latest_replay_at, ttl):
    path = cache_path(data_dir, player)
    path.parent.mkdir(parents=True, exist_ok=True)
    doc = {...}
    temporary = path.with_suffix(".json.tmp")
    temporary.write_text(json.dumps(doc, ensure_ascii=False), encoding="utf-8")
    os.chmod(temporary, 0o600)
    os.replace(temporary, path)
```

- 文件名用玩家名哈希，避免路径/中文/长度问题。
- `payload` 原样保存门户 `/statistics/api/build` 的返回；`null` 也保存（TTL 10 分钟）。
- 清理：超过 7 天未更新的文件删除。

### 5.2 `QueryCore.player_decks` 先读缓存

```python
# 示意
def player_decks(self, name):
    latest = 0
    if self.store is not None:
        latest = max((r.get("recorded_at") or 0 for r in self.store.replays_for_player(name)), default=0)
    hit = read_precomputed(self.data_dir, name, latest) if self.data_dir else _MISS
    if hit is not _MISS:
        return hit
    return self._cached(("decks", name), 300.0,
                        lambda: self.portal.get_json("/statistics/api/build", {"player": name}))
```

`QueryCore.__init__` 增加 `data_dir` 参数；`query_setup` 传入 `data_dir`。

### 5.3 脚本 `tools/precompute_query_cache.py`

**顺序：先前 100，再订阅**（用户 2026-11-06 确认）。

```text
参数：--data-dir /opt/ygobot/data --limit 60 --timeout 300 --dry-run
流程：
  1. 读 config.json，构造 PortalClient(timeout=300)
  2. 目标列表（按优先级）：
       a. stat_current_top100 的 100 名玩家
       b. subscriptions 去重玩家（约 30，与前 100 去重）
     两组各自按缓存文件的 fetched_at 从旧到新排序；没有缓存的排最前。
  3. 对每个玩家：
       latest = 该玩家最新录像时间
       缓存存在且 latest 匹配且未过期 -> skip
       调 /statistics/api/build，成功 -> write(ttl 24h)
       PortalBusy -> sleep 10 重试一次，仍失败记 busy
       其他异常 -> 记 error
  4. 每处理一个玩家检查守卫：PSI some avg10 > 40 / MemAvailable < 400MB /
     1 分钟 load > 2.5 -> 停止本轮
  5. 达到 --limit（默认 60）或 90 分钟即停；下一轮从最旧的继续，
     不需要单独的进度文件，缓存 fetched_at 本身就是游标。
  6. 日志 data/logs/query-precompute.log，一行一个玩家，不含隐私内容
```

覆盖节奏：前 100 + 订阅约 130 人，每晚 60 人，约两到三晚覆盖一轮；之后按 fetched_at 轮转刷新。
磁盘估算：130 × 约 250KB ≈ **32MB**，仍低于 50MB 上限。

### 5.4 systemd

```ini
# query-precompute.service（示意）
[Service]
Type=oneshot
User=ygo
WorkingDirectory=/opt/ygobot
ExecStart=/usr/bin/python3 /opt/ygobot/tools/precompute_query_cache.py --data-dir /opt/ygobot/data --limit 60 --timeout 300
Nice=10
IOSchedulingClass=best-effort
IOSchedulingPriority=7
MemoryMax=300M
```

```ini
# query-precompute.timer（示意）
[Timer]
OnCalendar=*-*-* 05:30:00
RandomizedDelaySec=300
Persistent=true
```

## 六、补丁 5：测试

| 测试 | 断言 |
|---|---|
| `test_query_gate.py` | 3 条搜索 + 1 条构筑并发，搜索不被构筑阻塞；轻组满返回 429 retry_after=1；重组满返回 3 |
| `test_query_busy.py` | 门户 503 JSON `query_busy/retry_after` → `PortalBusy`；query_api 返回 503 `query_busy` + `Retry-After`；HTML 503 → `query_unavailable` |
| `test_query_singleflight.py` | 同一 key 5 并发只打 1 次门户，其余 busy；不同 key 可并行（用假 portal 计数） |
| `test_query_cache_concurrency.py` | 旧 `_compute_lock` 已移除：慢 key 不阻塞快 key（时间断言） |
| `test_query_precompute.py` | 写/读/过期/新录像跳过/路径哈希/权限 600/`null` 缓存 |
| `test_query_retry.py` | 429/503 响应头与 JSON 字段符合安卓契约 |

不跑真实门户、不发 QQ、不改生产 DB。

## 七、工作流、上线顺序与回滚

### 7.0 工作流（用户 2026-11-06 要求）

**先修改 → 再验证 → 最后部署 → 上传 GitHub**；**不得改动主分支里的安卓端代码（`clients/android/**`）**。

前置条件：

1. 等另一个对话的部署完全结束（用户会通知开始）；期间不做生产写入。
2. `git fetch origin`，确认 `origin/master` 与线上代码一致；若其他对话有新提交，先同步再做。
3. **直接在 `master` 上改，不新开分支**（用户 2026-11-06 确认）。开始前 `git fetch origin`，要求 `git status` 干净、本地 master 与 `origin/master` 一致；其他对话若还有未提交改动，等其提交/推送后再开始，不在脏树上叠加。

修改与验证：

- 只改本补丁列出的文件；改完 `py_compile` + 新增单测 + 假 portal 并发测试。
- 不跑真实 QQ、不发消息、不改生产 DB。

部署：

- 备份 4 个运行文件和 config；scp；`chown ygo:ygo`；等 `claimed=0` 再重启 collector。
- 部署后验证 8787/8443 健康、搜索/订阅/构筑各一次、429/503 计数、`Retry-After`。

GitHub：

- 只 `git add` 本补丁路径：`bot/query_core.py`、`bot/query_api.py`、`bot/watch_api.py`、`bot/query_setup.py`、`bot/query_precompute.py`、`tools/precompute_query_cache.py`、`deploy/systemd/query-precompute.*`、`config.example.json`、`tests/test_query_*.py`、`docs/QUERY_PERF_*.md`。
- **禁止 `git add -A`**；提交前检查 `git diff --cached --name-only`，出现 `clients/android/` 就中止。
- 不提交 `config.json`、`data/`、密钥、证书、缓存文件。
- 直接 `git push origin master`（不新开分支）。推前 `git fetch origin`：若 `origin/master` 已移动，先 `git pull --rebase origin master`，把本补丁重新 `py_compile` + 跑受影响测试后再推；若 rebase 冲突，停下同步，不强行覆盖。

### 7.1 阶段 1（补丁 1–3 + 配置）

- 备份 `bot/query_core.py`、`bot/query_api.py`、`bot/watch_api.py`、`bot/query_setup.py`、`config.json`。
- 本地改 → `py_compile` → scp → `chown ygo:ygo`。
- 等 `claimed=0` 再重启 `ygo-collector`；重启前记录 WAL/内存。
- 验证：8787/8443 健康；搜索/订阅/构筑各打一次；429/503 计数；`query_busy` 带 `Retry-After`。

### 7.2 阶段 2（补丁 4 + systemd；先前 100，再订阅）

- 新增 `bot/query_precompute.py`、`tools/precompute_query_cache.py`、unit 文件。
- 重启 collector 让 `player_decks` 读缓存。
- 先 `--dry-run` 一个前 100 玩家，确认文件/大小/日志；再 `systemctl start query-precompute.service` 手动跑一轮（默认 60 人上限，先前 100）；最后 enable timer。
- 约两到三晚覆盖前 100 + 订阅；每晚 05:30，单轮 60 人 / 90 分钟上限。

### 7.3 阶段 3（WAL）：单独低峰窗口，不与阶段 1/2 同日。

回滚：

- 恢复上述 4 个 py 文件和 config，重启 collector；
- `systemctl disable --now query-precompute.timer`，删除 unit；
- `data/query-cache/` 可保留（无副作用），也可删除；
- 闸门可先用配置降级，不必回滚代码。

## 八、内存与磁盘（重申）

| 项 | 增量 |
|---|---|
| 轻/重信号量 | 几个对象 |
| `_inflight` + `_negative` | ≤128 条时间戳，<100KB |
| 预计算读取 | 单次 ≤250KB，进现有 8MiB LRU |
| 预计算脚本 | 单响应 1–8MB 瞬时，写完释放 |
| 磁盘 | 60 玩家约 1–15MB |

不会把全部预计算结果放内存。

## 九、风险与未决

- 门户 build 本身仍是分钟级；预计算只覆盖订阅玩家，新玩家/新录像后的首次查询仍可能 busy。
- 安卓端必须实现“只对 query_busy 重试”；否则 busy 仍会显示为错误。
- `_cached` 改动影响所有查询，必须用假 portal 做并发测试，防止同 key 重复计算或缓存穿透。
- `latest_replay_at` 每次查询要读一次 `replays` 表；如成为热点，可加 30 秒小缓存。
- 预计算脚本读 `subscriptions` 用只读连接，WAL 模式下不阻塞写入，但会看到最新快照。
- 09:07 的 `ygo-web` 重启来源仍未确认；阶段 1/2 部署前需确认没有其他聊天同日操作。
- WAL checkpoint 不在本补丁内，单独评估。
