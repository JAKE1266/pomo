# 更新日志

本项目遵循 [Keep a Changelog](https://keepachangelog.com/zh-CN/1.1.0/) 格式,
版本号遵循 [语义化版本](https://semver.org/lang/zh-CN/)。

## [1.0.1] - 2026-11-28

### 修复
- 移除浮动 Git 运行时依赖,将 cjktable 0.2.0 及许可证私有 vendor 到 `pomo._vendor`
- 删除重复打包的顶级 `cjktable`,wheel/sdist 现在只提供 `pomo` 顶层包
- 会话写入增加跨进程锁、写前重载、唯一临时文件、fsync 与原子替换,杜绝并发覆盖
- CLI 标准流统一 UTF-8,修复 cp1252 环境下中文帮助与输出崩溃
- 拒绝 `NaN` / `Infinity` 分钟数,避免写入非法 JSON 数值

### 改进
- 新增旧快照、8 进程并发写入与 cp1252 回归测试,共 20 项单元测试
- 新增已安装 wheel 冒烟测试、sdist 清单与真实 wheel/sdist CI
- CI 固定 Ubuntu 24.04,在仓库外离线安装发行 wheel 后运行测试

## [1.0.0] - 2026-11-21

### 新增
- `pomo start` 终端单行刷新倒计时 + 进度条(CJK 标签对齐,渲染来自 cjktable)
- `--label` 标签、`--break` 休息模式(默认 5 分钟)、结束响铃
- Ctrl+C 中断按实际时长记录,不丢失专注痕迹
- 会话 JSON 存储(临时文件 + 原子替换);`--store` 自定义路径
- `pomo stats`:今日 / 累计次数与分钟数、按标签汇总;`--json` 输出
- `--instant` 直接记录整段时长(测试 / 补录)
- 17 个单元测试;GitHub Actions 三系统 × 三 Python 版本 CI
