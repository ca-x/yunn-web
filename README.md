# 韵声 · Yunn

[官网](https://ca-x.github.io/yunn-web/) · [下载](https://github.com/ca-x/yunn-web/releases)

Node 24、GitHub CLI（本地 gh auth login）、curl：`npm ci && npm run build`。用 `npm run dev` 预览 /yunn-web/。Pages 在 main 更新、发布及每半小时构建。分别查找本仓库中完整的客户端与 Bridge 包、GHCR 匿名可拉取的双架构 Core 镜像。浏览器直接获取樱桃商店价格，不可用时显示带日期的参考价（src/snapshot.json），授权由 Core 管理。

GitHub 自动生成的 Source code 是官网源码。韵声程序版本以发布说明中的 Commit 为准。截图和部署样例来自韵声。许可见 public/LICENSE。Manrope 使用 SIL OFL 1.1；Astro、Tailwind CSS 使用 MIT。

Android 通过独立的 `android-vX.Y.Z` 正式 Release 更新。只有 `yunn-client-android-arm64.apk` 和 `ANDROID-SHA256SUMS` 同时上传完成才会在首页首屏和下载区显示 APK 直链；不会改变桌面端、Bridge 和 Docker 的版本。开发者：虫子樱桃（czytcn@gmail.com）。

官网构建按 GHCR 原始标签分页，排除单架构标签和预发布版，再按版本号从高到低验证 Linux amd64、arm64 清单。`node --test scripts/core-version.test.mjs` 可离线检查跨页、回退与异常游标。

`clients.json` 只输出完整移动端的最新版本号，如 `{"android":"0.3.18"}`。预留 `ios` 和 `ipados`：使用 `<平台>-vX.Y.Z`、`yunn-client-<平台>-arm64.ipa` 和大写平台名加 `-SHA256SUMS`；仅用于允许分发的安装包。
构建时验证完整客户端 Release 的 Ed25519 签名与附件信息，原样分发 desktop/ 和 android/ 下的 latest.json、latest.json.sig。

## 双语功能导览与实机图

`src/Features.astro` 维护中文与英文的场景、入口、授权前提和替代文本。图片取自本地运行的韵声界面，示例曲库、搜索结果和歌词为测试数据，不代表第三方音源可播或包含任何订阅。`public/` 中保留原来的三张 `pc-*.webp`，新增以下独立截图：

| WebP 文件 | 截图来源 |
| --- | --- |
| `palettes`、`palettes-mint`、`palettes-classic` | `#palettes` Linux 桌面端 0.3.68 加载播放器主题 0.1.3 正式包，展示黑胡桃、薄荷苏打和网易云音乐配色；不同于 Web 播放页和电台主题 |
| `radio`、`radio-prism`、`radio-web` | `#radio` 世界电台：Linux 原生窗口加载插件页面（胡桃木、光阵立方）、Web 广播页（弧光调谐）；使用模拟目录与播放状态，不含实际电台流 |
| `library`、`online` | Web 曲库两页，使用合成封面、专辑和在线检索结果 |
| `playing`、`lyrics`、`lyrics-versions-web` | Web 播放页的磁带机、同步歌词和歌词版本候选预览 |
| `dsp`、`dna` | Web 声音效果面板、音乐 DNA 相似歌曲 |
| `recognition-index` | Web 管理端声纹识别插件，索引进度为示例数据 |
| `recognition`、`recognition-listening`、`recognition-result` | 桌面端搜索框旁的听歌识曲入口、采音中及匹配结果弹窗 |
| `lyrics-desktop`、`lyrics-versions` | 桌面底栏点专辑封面，悬停完整歌词区，点右上角「歌词版本」查看候选；测试 Core 离线提供示例候选 |
| `mini` | 同一首测试曲目在 Linux 桌面迷你播放器中播放 |

桌面截图来自独立 Xvfb 中运行的 Linux 客户端。测试 Core 仅通过隔离回环地址连接，索引临时合成信号。点击「开始识别」后，虚拟麦克风按实时速度输入 8 秒带噪声和回声的同源信号，客户端提取特征，由 Core 实际匹配。未使用真实声卡、私人音乐或外部音源。识别结果与歌词候选的测试数据来源不同，后者不验证联网查词。

替换图片时仅取应用内容，排查私人资料、凭据和其他窗口，转换为不带元数据的 WebP。保持文件名与 `data-shot` 对应，并同步更新两种语言的说明。未引入新的运行依赖。

构建后在已安装 Playwright 和 Chromium 的 Python 环境运行 `python -B scripts/check-site.py`（仅本地测试，Playwright 为 Apache-2.0）。脚本自行在随机回环端口提供 `dist/`，不必另开预览服务。检查中英文、深浅色、减弱动效、320/390/680/760/768/1024/1360 px 下的横向溢出和 23 张图的解码、鼠标与键盘打开、2× 放大、原图链接、关闭和焦点返回。另测无 JS 直链、语言切换、锚点、Docker 命令复制和模拟商店不可用时的参考价。新增图片时同步维护脚本里的 `SHOTS`。

## Release automation

`Watch Yunn release tags` polls the private repository every 15 minutes (GitHub may delay schedules). Run it manually for immediate discovery. Only stable tags after 0.3.22 are eligible. `server-v` builds Core, `desktop-v` desktop and Android, `android-v` Android, `bridge-v` Bridge and `core-v` all targets. Never move a release tag. Retry failed jobs on the original run; do not overwrite published versions.

`Build Yunn` on main: `check` tests access and key identities, `build` tests compilation without publishing, `publish` releases the pinned tag. Protect main and restrict the `source-read`, `binary-sign` and `image-publish` environments to main. The read-only deploy key is only for source access. Signing jobs use public scripts and isolated signing credentials. Grant this repository Actions Write access to the existing public GHCR package; no cross-repository PAT is required. Image revision tags `image-vX.Y.Z` point to website commits, with the source SHA in the annotation.

## 国内镜像发布

- 稳定版以 `ghcr.io/ca-x/yunn-core:X.Y.Z` 为准。发布完成后将同一摘要的完整镜像（linux/amd64 linux/arm64）同步至 `docker.cnb.cool/dot-me/ca-x/yunn-core:X.Y.Z`，不修改 `latest`。同版摘要冲突或权限错误直接停止。
- 在 GitHub 组织允许本仓库读取 Actions secret `CNB_TOKEN`，仅授予指定 CNB 仓库镜像读写权限，并允许公开匿名拉取。同步不依赖私有源码凭据。上传后先匿名核对摘要、架构并实际拉取，再刷新 Pages；官网构建还会重新核对，不通过则隐藏国内地址。
- 失败时无需重发二进制，在 main 上重新运行 `gh workflow run cnb.yml -R ca-x/yunn-web --ref main -f version=0.3.55`（替换为已发布的目标版本）。本地匿名检查：`bash .github/ci/cnb.sh verify 0.3.55`。仅在 Linux amd64 使用已固定校验值的 regctl。

### macOS 构建

只验证桌面端的两种 Mac 包时，执行 `gh workflow run build.yml -R ca-x/yunn-web --ref main -f tag=desktop-v0.3.66 -f mode=build-macos`（替换为实际桌面标签）。使用和发行相同的编译、架构及 ad hoc 签名检查，不构建其他平台、不签发更新清单、不修改 Release。应在两个任务中看到 Ubuntu 和 SDK 设置步骤成功；如该步跳过，检查仓库变量。

仓库管理员确认接受 [Apple Xcode 与 SDK 协议](https://www.apple.com/legal/sla/docs/xcode.pdf) 后，可在 Actions **仓库变量**设置 `YUNN_APPLE_LICENSE_ACCEPTED=true`。之后使用 [apple-cross-action](https://github.com/ShintoKosei/apple-cross-action) 在 Ubuntu 24.04 上构建桌面端与 Bridge 的 Intel 和 Apple Silicon 包，保留 macOS 13 最低目标、应用临时签名和原有归档格式。交叉编译不运行 macOS 程序，仍需真机验证。变量未设置时用原生 runner；历史版本若依赖 `iconutil`，需恢复原生构建。
