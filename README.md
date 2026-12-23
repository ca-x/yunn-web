# 韵声 · Yunn

[官网](https://ca-x.github.io/yunn-web/) · [下载](https://github.com/ca-x/yunn-web/releases)

Node 24、GitHub CLI（本地 gh auth login）、curl：`npm ci && npm run build`。用 `npm run dev` 预览 /yunn-web/。Pages 在 main 更新、发布及每半小时构建。分别查找本仓库中完整的客户端与 Bridge 包、GHCR 匿名可拉取的双架构 Core 镜像。浏览器直接获取樱桃商店价格，不可用时显示带日期的参考价（src/snapshot.json），授权由 Core 管理。

GitHub 自动生成的 Source code 是官网源码。韵声程序对应源码请使用发布附件 yunn-source-*.tar.gz。截图和部署样例来自韵声。许可见 public/LICENSE。Manrope 使用 SIL OFL 1.1；Astro、Tailwind CSS 使用 MIT。
