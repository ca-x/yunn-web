# 韵声 · Yunn

[官网](https://ca-x.github.io/yunn-web/) · [下载](https://github.com/ca-x/yunn-web/releases)

Node 24、GitHub CLI（本地 gh auth login）、curl：`npm ci && npm run build`。用 `npm run dev` 预览 /yunn-web/。Pages 在 main 更新、发布及每半小时构建。分别查找本仓库中完整的客户端与 Bridge 包、GHCR 匿名可拉取的双架构 Core 镜像。浏览器直接获取樱桃商店价格，不可用时显示带日期的参考价（src/snapshot.json），授权由 Core 管理。

GitHub 自动生成的 Source code 是官网源码。韵声程序版本以发布说明中的 Commit 为准。截图和部署样例来自韵声。许可见 public/LICENSE。Manrope 使用 SIL OFL 1.1；Astro、Tailwind CSS 使用 MIT。

Android 通过独立的 `android-vX.Y.Z` 正式 Release 更新。只有 `yunn-client-android-arm64.apk` 和 `ANDROID-SHA256SUMS` 同时上传完成才会在首页首屏和下载区显示 APK 直链；不会改变桌面端、Bridge 和 Docker 的版本。开发者：虫子樱桃（czytcn@gmail.com）。

官网构建按 GHCR 原始标签分页，排除单架构标签和预发布版，再按版本号从高到低验证 Linux amd64、arm64 清单。`node --test scripts/core-version.test.mjs` 可离线检查跨页、回退与异常游标。

`clients.json` 只输出完整移动端的最新版本号，如 `{"android":"0.3.18"}`。预留 `ios` 和 `ipados`：使用 `<平台>-vX.Y.Z`、`yunn-client-<平台>-arm64.ipa` 和大写平台名加 `-SHA256SUMS`；仅用于允许分发的安装包。
构建时验证完整客户端 Release 的 Ed25519 签名与附件信息，原样分发 desktop/ 和 android/ 下的 latest.json、latest.json.sig。

## Release automation

`Watch Yunn release tags` polls the private repository every 15 minutes (GitHub may delay schedules). Run it manually for immediate discovery. Only stable tags after 0.3.22 are eligible. `server-v` builds Core, `desktop-v` desktop and Android, `android-v` Android, `bridge-v` Bridge and `core-v` all targets. Never move a release tag. Retry failed jobs on the original run; do not overwrite published versions.

`Build Yunn` on main: `check` tests access and key identities, `build` tests compilation without publishing, `publish` releases the pinned tag. Protect main and restrict the `source-read`, `binary-sign` and `image-publish` environments to main. The read-only deploy key is only for source access. Signing jobs use public scripts and isolated signing credentials. Grant this repository Actions Write access to the existing public GHCR package; no cross-repository PAT is required. Image revision tags `image-vX.Y.Z` point to website commits, with the source SHA in the annotation.
