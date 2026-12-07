# Rules
loon&qx

## QX / Loon 分流规则（自动同步）

`QX/` 和 `Loon/` 里的 6 条规则来自 MagicRule（magicrule.pages.dev），每天上午 10 点（北京时间）由 GitHub Actions 自动拉上游更新，有变化就自动提交。

| 规则 | 上游来源 |
| --- | --- |
| APNs | rule2-ze9.pages.dev（MagicRule 镜像） |
| Cloudflare | magicrule.pages.dev |
| IMDB | magicrule.pages.dev |
| TMDB | magicrule.pages.dev |
| TestFlight | magicrule.pages.dev |
| Vercel | magicrule.pages.dev |
| AIGC | Rabbit-Spec（仅 Loon，另补 3 条手动规则） |

## 订阅地址

### QuantumultX（`[filter_remote]`）

```
https://raw.githubusercontent.com/puyoopuyoo/Rules/main/QX/APNs.list, tag=APNs, force-policy=Proxy, enabled=true
https://raw.githubusercontent.com/puyoopuyoo/Rules/main/QX/Cloudflare.list, tag=Cloudflare, force-policy=Proxy, enabled=true
https://raw.githubusercontent.com/puyoopuyoo/Rules/main/QX/IMDB.list, tag=IMDB, force-policy=Proxy, enabled=true
https://raw.githubusercontent.com/puyoopuyoo/Rules/main/QX/TMDB.list, tag=TMDB, force-policy=Proxy, enabled=true
https://raw.githubusercontent.com/puyoopuyoo/Rules/main/QX/TestFlight.list, tag=TestFlight, force-policy=Proxy, enabled=true
https://raw.githubusercontent.com/puyoopuyoo/Rules/main/QX/Vercel.list, tag=Vercel, force-policy=Proxy, enabled=true
```

### Loon（`[Remote Rule]`）

```
https://raw.githubusercontent.com/puyoopuyoo/Rules/main/Loon/APNs.list, policy=Proxy, tag=APNs, enabled=true
https://raw.githubusercontent.com/puyoopuyoo/Rules/main/Loon/Cloudflare.list, policy=Proxy, tag=Cloudflare, enabled=true
https://raw.githubusercontent.com/puyoopuyoo/Rules/main/Loon/IMDB.list, policy=Proxy, tag=IMDB, enabled=true
https://raw.githubusercontent.com/puyoopuyoo/Rules/main/Loon/TMDB.list, policy=Proxy, tag=TMDB, enabled=true
https://raw.githubusercontent.com/puyoopuyoo/Rules/main/Loon/TestFlight.list, policy=Proxy, tag=TestFlight, enabled=true
https://raw.githubusercontent.com/puyoopuyoo/Rules/main/Loon/Vercel.list, policy=Proxy, tag=Vercel, enabled=true
https://raw.githubusercontent.com/puyoopuyoo/Rules/main/Loon/AIGC.list, policy=Proxy, tag=AIGC, enabled=true
```

策略组名字（上面例子里的 `Proxy`）按自己的配置改。

## 同步说明

- 同步脚本：`scripts/sync.py`（只用 Python 标准库），上游地址写在脚本里的 `SOURCES`。
- 定时任务：`.github/workflows/sync-rules.yml`，每天跑一次，也可以在 Actions 页点 Run workflow 手动跑。
- `QX/` 和 `Loon/` 下的文件是自动生成的，不要手动改，改了下次同步会被覆盖。
- 注意：上游文件的下载地址是写死的，如果 MagicRule 改了文件名，同步会失败（Actions 里能看到红叉），到时按规则页上的新地址更新 `scripts/sync.py` 里的 `SOURCES`。
