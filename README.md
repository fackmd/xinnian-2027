# 🎆 烟火新年 2027

一个「元旦 + 新年」主题的跨年小应用：**网页版（iPhone / 安卓 / 电脑都能开）和安卓 APK 共用同一套页面**。朋友们进同一个房间，就能看到谁在线、在公屏互发祝福、一起放烟花、一起倒数迎接新年。

## 功能

- **⏱ 元旦倒计时**：实时倒数到 2027 年 1 月 1 日 0 点；到点自动全屏「新年快乐」+ 烟花齐放。
- **🟢 此刻在线**：同一房间的好友列表，带头像、昵称、设备（🍎 苹果 / 🤖 安卓 / 💻 网页）和在线时长；心跳 + 离线遗嘱，掉线自动消失。
- **📮 公屏祝福**：房间共享祝福墙，每人最多 40 字；新朋友进房自动同步历史；自己的祝福可删除，7 天前自动过期。
- **🎆 一起放烟花**：点「放一朵烟花」，同房间所有在线好友屏幕一起炸开，并提示是谁放的。
- **🧧 新年签**：抽一支 2027 新年签，可一键分享到公屏。
- **🎉 一键祝福**：8 条现成新年祝福快捷填入。
- **🏠 房间系统**：默认房间 `2027`，可自建 4–8 位字母/数字房间号；自动生成邀请文案，复制发给好友。
- **✨ 新年氛围**：红金夜景、摇摆灯笼、飘雪、倒计时卡片、烟花画布、抽签动画。
- **📱 网页版可「添加到主屏幕」**：带 manifest、图标、Service Worker，iPhone Safari 里分享 → 添加到主屏幕，像一个 App。

## 目录结构

```
xinnian-2027/
├─ web/                        # 网页版（同时是 APK 里的页面）
│  ├─ index.html               # 全部界面 + 逻辑（单文件）
│  ├─ mqtt.min.js              # MQTT 浏览器客户端（本地打包；CI 从 unpkg 拉取）
│  ├─ manifest.webmanifest     # PWA 清单
│  ├─ sw.js                    # 网络优先的离线壳
│  ├─ icons/                   # 图标（脚本生成）
│  └─ fonts/                   # 标题字体（CI 从 unpkg 拉取）
├─ android/                    # 安卓 WebView 壳工程（Gradle）
│  └─ app/src/main/java/com/xinnian/fireworks/MainActivity.java
├─ .github/workflows/build.yml # 云端自动编译 APK + 部署 GitHub Pages
├─ scripts/
│  ├─ serve.js                 # 本地预览网页：node scripts/serve.js
│  ├─ make_icons.py            # 生成图标（Pillow）
│  └─ prepare_assets.sh        # 拉取字体/MQTT 客户端、生成图标、同步网页到安卓资源
└─ README.md
```

## 怎么玩

1. **网页版**：打开 `https://fackmd.github.io/xinnian-2027/`。
2. **安卓版**：下载 Release 里的 `xinnian-2027.apk`（地址：`https://github.com/fackmd/xinnian-2027/releases/download/apk-latest/xinnian-2027.apk`）安装即可（Android 7.0+，需要联网）。
3. 第一次打开：填昵称、选头像、确认房间号 → 进入房间。
4. 点右上角「房间」→「复制邀请」，把链接 / 房间号发给好友；好友打开（或输入同一房间号）后，就能互相看到在线、一起发祝福、放烟花了。
5. iPhone 用户：Safari 打开网页版 → 分享 → 「添加到主屏幕」，体验和 App 一样。

> 网页版和 APK 里是同一套页面、同一个实时房间，安卓和苹果用户可以直接互通，不需要分别建房。

## 联机原理（不需要自建服务器）

- 实时通信使用公共 MQTT Broker：`wss://broker.emqx.io:8084/mqtt`（EMQX 公共服务器，浏览器和 WebView 直接走 WebSocket）。
- 房间主题：`xinnian2027/v1/r/<房间号>/...`
  - `p/<uid>`：在线状态（每 15 秒心跳 + LWT 离线遗嘱）
  - `b/<id>`：祝福消息（空消息表示删除）
  - `hi`：新人报到，在线的人重新广播自己的在线状态
  - `sync` / `h/<reqId>`：新人进房时向在线好友请求最近 80 条祝福快照，所有人订阅并去重合并（**即使服务器不支持保留消息，晚来的人也能看到历史**）
  - `fx`：放烟花广播
- 因为公共 Broker 不保证留存消息，所以设计了 `hi` + `sync/h` 同步；已在 EMQX 公共服务器上实测可用。

### 内容与隐私提醒

公共 MQTT 服务器上的主题对任何人都是可订阅的。房间号只是「约定命名」，**不要在公屏里发个人联系方式、住址、账号口令等敏感信息**；房间号可以起得难猜一点（如 `XNY2027`）。

想换成自己的私有服务器：在 `web/index.html` 顶部修改 `BROKER`（任何支持 WebSocket 的 MQTT Broker，如 EMQX / Mosquitto 开 8084 或 9001 端口）即可，网页版和 APK 会一起生效（APK 重新打包）。

## 部署网页 & 云端打 APK（GitHub Actions）

仓库推到 `main` 分支后，`.github/workflows/build.yml` 会自动：

1. 用 JDK 17 + Gradle 8.7 编译 `android/`，生成 Debug APK；
2. 把 APK 发到 Release（标签 `apk-latest`），下载地址：
   `https://github.com/<owner>/<repo>/releases/download/apk-latest/xinnian-2027.apk`
3. 把 `web/` 部署到 GitHub Pages。

`web/index.html` 顶部的 `WEB_URL` 已设为 `https://fackmd.github.io/xinnian-2027/`（与 GitHub Pages 地址对应），这样**在 APK 里点「复制邀请」**也能发出网页链接给苹果用户。如果 fork 到别的账号/仓库名，记得改成自己的 Pages 地址。

> 仓库里只提交文本源码：`mqtt.min.js`、标题字体和图标由 `scripts/prepare_assets.sh` 在构建时从 unpkg 拉取 / 用 Pillow 生成，再同步进安卓资源目录。

## 本地构建 APK（需要电脑）

环境：JDK 17、Android SDK（platform 34 + build-tools）、Gradle 8.7。

```bash
bash scripts/prepare_assets.sh          # 拉资源 + 生成图标 + 同步网页到安卓资源目录
cd android && gradle assembleDebug      # 产物：app/build/outputs/apk/debug/app-debug.apk
```

安装：`adb install -r android/app/build/outputs/apk/debug/app-debug.apk`，或者把 APK 发到手机上安装（需允许「安装未知来源应用」）。

> 说明：这是 Debug 签名的安装包，适合自己和朋友直接安装；如果要上架应用商店，需要另行配置发布签名。

## 本地预览网页版

```bash
node scripts/serve.js
# 打开 http://127.0.0.1:8787
```

想用手机在局域网里测试，需要把 `serve.js` 的监听地址从 `127.0.0.1` 改为 `0.0.0.0`，再用电脑局域网 IP 访问。

## 想继续改的地方

| 想改什么 | 改哪里 |
| --- | --- |
| 默认房间号、年份文案 | `web/index.html` 里 `setupYear()` 与 `room = '2027'` |
| 祝福快捷语、新年签内容 | `QUICK`、`FORTUNES` 数组 |
| 头像表情 | `EMOJIS` 数组 |
| 祝福字数上限 / 保留天数 | `MAX_BLESS`、`KEEP_DAYS` |
| 主题配色 | CSS 变量 `:root` |
| 实时服务器 | `BROKER`、`TOPIC_ROOT` |
| 应用名 / 包名 / 图标 | `strings.xml`、`android/app/build.gradle`、`scripts/make_icons.py` |

## 测试记录（2026-12-22）

- 网页版：本机 `node scripts/serve.js` + 浏览器实测通过；无横向溢出，移动端 440px 宽度布局正常。
- 协议联调（用独立 MQTT 客户端模拟「安卓好友 阿福」和「晚到的苹果好友 小年」）：
  - 进房后互相看到在线（含设备标签、在线时长）；
  - 双方公屏祝福双向实时到达；删除自己的祝福后，对端同步消失，晚到好友的历史快照里也不包含已删祝福；
  - 晚到好友进房后，通过 `hi` 拿到所有在线好友，通过 `sync/h` 合并到之前的 3 条祝福；
  - 放烟花事件双向到达，计数正确；
  - 切换房间后旧房间在线状态被清除，新房间重新连接成功。
- 安卓 APK：开发环境（iPhone 沙盒）没有 Java/Android SDK，未能在本地编译；工程按 AGP 8.5.2 + Gradle 8.7 + JDK 17 配置，交由 GitHub Actions 的 `ubuntu-latest` 云端构建。
