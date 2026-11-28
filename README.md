# pomo

> 零依赖的番茄钟:终端倒计时 + 会话记录 + 标签统计。
> Ctrl+C 中断也不会丢记录——按实际专注时长入账。

![Python](https://img.shields.io/badge/python-3.9%2B-blue)
![License](https://img.shields.io/badge/license-MIT-green)
![Dependencies](https://img.shields.io/badge/dependencies-0-blue)
![Tests](https://img.shields.io/badge/tests-20%20passing-success)

## ✨ 特性

- ⏱ **终端倒计时**:单行刷新的进度条,CJK 标签对齐(渲染来自 cjktable)
- 🏷 **标签统计**:`--label 写作`,今日 / 累计的次数与分钟数一目了然
- ☕ **休息模式**:`--break` 默认 5 分钟
- 🛡 **中断友好**:Ctrl+C 按实际时长入账,急事离开不留空白
- 📄 **本地存储**:一个 JSON 文件(跨进程锁 + fsync + 原子替换),`--store` 随意分库
- 🔕 **零打扰**:无网络、无后台进程,跑完即止

## 📦 安装

```bash
git clone https://github.com/JAKE1266/pomo.git
cd pomo
PYTHONPATH=src python -m pomo --help  # 克隆即用,无需安装 cjktable

python -m pip install .              # 或安装为命令(获得 pomo 命令)
```

## 🚀 快速上手

```bash
pomo start 25 --label 写作       # 25 分钟专注,结束响铃
pomo start 5 --break             # 5 分钟休息
pomo stats                       # 今日 / 累计统计
pomo start 30 --instant          # 忘了开番茄钟?补录一段
```

### 效果预览

```
写作      ██████████████░░░░░░░░░░░░░░ 14:02 / 25:00
(倒计时结束)
[专注结束] 写作 · 25.0 分钟(完成)

$ pomo stats
今日(2026-11-21):2 次 · 30.0 分钟
累计:2 次 · 30.0 分钟

按标签(累计):
  写作  1 次 · 25.0 分钟
  散步  1 次 · 5.0 分钟
```

## 🧰 用法一览

```
pomo start [分钟] [选项]
  -l, --label 文本   标签(如 写作 / 复习)
  -b, --break        休息模式(默认 5 分钟)
  --instant          跳过倒计时直接记录(测试 / 补录)
  --store 路径       会话文件路径(默认 ~/.pomo/sessions.json)

pomo stats [--store 路径] [--json]
```

## ❓ 常见问题

**Q: 数据存哪?**
默认 `~/.pomo/sessions.json`,纯本地文件;`--store` 可按项目分库。

**Q: 中途 Ctrl+C 会丢记录吗?**
不会。已专注的时长按实际值入账(至少 0.1 分钟),急事走人也不留空白。

**Q: 想发布到 PyPI?**
`pomo` 是占位名,发布前请在 `pyproject.toml` 换一个未被占用的名字。

## 📁 项目结构

```
pomo/
├── .github/workflows/ci.yml   # CI:三系统 × Python 3.9-3.13
├── src/pomo/
│   ├── _vendor/cjktable/         # 私有 cjktable 0.2.0(含许可证)
│   ├── core/
│   │   ├── timer.py              # 进度条渲染
│   │   └── sessions.py           # 并发安全会话存储与统计
│   └── cli.py                    # 命令行入口
├── tests/                        # 20 个单元测试 + 已安装冒烟
└── pyproject.toml
```

## 🧪 开发与测试

```bash
PYTHONPATH=src python -m unittest discover -s tests -v
```

> cjktable 0.2.0 已私有 vendor 到 `pomo._vendor.cjktable`,运行时零依赖;
> CI 会构建 wheel/sdist,在三系统 × Python 3.9/3.11/3.13 下离线安装真实 wheel,
> 在仓库外运行已安装冒烟与全部单元测试。

## 🗺 路线图

- [ ] `pomo list` 会话明细
- [ ] 连续专注天数(streak)
- [ ] 结束时可选系统提示音之外的自定义命令钩子

## 📄 许可证

[MIT](LICENSE) —— 可自由使用、修改与分发。

---

*同系列项目:[PyToolBox](https://github.com/JAKE1266/py-toolbox) 多功能工具箱 · [CashBook](https://github.com/JAKE1266/cashbook) 命令行记账本 · [gitdash](https://github.com/JAKE1266/gitdash) Git 终端仪表盘 · [DevBox](https://github.com/JAKE1266/devbox) 前端开发工具箱 · [csvq](https://github.com/JAKE1266/csvq) SQL 查 CSV · [cjktable](https://github.com/JAKE1266/cjktable) CJK 排版微库 · [duviz](https://github.com/JAKE1266/duviz) 磁盘占用可视化 · [httpoke](https://github.com/JAKE1266/httpoke) HTTP 调试工具 · [mdown](https://github.com/JAKE1266/mdown) Markdown→HTML · [msite](https://github.com/JAKE1266/msite) 静态文档站 · [crony](https://github.com/JAKE1266/crony) cron 表达式解析 · [termplot](https://github.com/JAKE1266/termplot) 终端数据图表 · [filewatch](https://github.com/JAKE1266/filewatch) 目录变更监控 · [packpeek](https://github.com/JAKE1266/packpeek) 压缩包检查与安全解压 · [statline](https://github.com/JAKE1266/statline) 统计摘要 · [difftool](https://github.com/JAKE1266/difftool) 文本差异 · [wordfreq](https://github.com/JAKE1266/wordfreq) 词频统计 · [hexview](https://github.com/JAKE1266/hexview) 十六进制查看器 · [quicktodo](https://github.com/JAKE1266/quicktodo) 待办清单 · [envcheck](https://github.com/JAKE1266/envcheck) .env 校验 · [ipcalc](https://github.com/JAKE1266/ipcalc) 子网计算器 · [quickjournal](https://github.com/JAKE1266/quickjournal) 速记日志 · [csv2md](https://github.com/JAKE1266/csv2md) CSV→Markdown · [namecase](https://github.com/JAKE1266/namecase) 命名风格转换 · [dirsinc](https://github.com/JAKE1266/dirsinc) 目录增量同步 · [stopwatch](https://github.com/JAKE1266/stopwatch) 正计时秒表 · [wordwrap](https://github.com/JAKE1266/wordwrap) 按显示宽度换行 · [mdtoc](https://github.com/JAKE1266/mdtoc) Markdown 目录生成 · [checksum](https://github.com/JAKE1266/checksum) 批量校验和 · [gitignore-gen](https://github.com/JAKE1266/gitignore-gen) .gitignore 模板 · [filefind](https://github.com/JAKE1266/filefind) 文件搜索 · [filedupe](https://github.com/JAKE1266/filedupe) 重复文件查找 · [passgen](https://github.com/JAKE1266/passgen) 密码/口令生成 · [logparse](https://github.com/JAKE1266/logparse) 访问日志分析 · [batchrename](https://github.com/JAKE1266/batchrename) 批量重命名 · [srttool](https://github.com/JAKE1266/srttool) SRT 字幕工具 · [unitconv](https://github.com/JAKE1266/unitconv) 单位换算 · [csvlint](https://github.com/JAKE1266/csvlint) CSV 数据校验 · [datecalc](https://github.com/JAKE1266/datecalc) 日期计算 · [jsonfmt](https://github.com/JAKE1266/jsonfmt) JSON 格式化 · [colortool](https://github.com/JAKE1266/colortool) 颜色换算与对比度 · [codec](https://github.com/JAKE1266/codec) 编解码工具 · [emoji](https://github.com/JAKE1266/emoji) emoji 处理*
