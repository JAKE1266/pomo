# 更新日志

本项目遵循 [Keep a Changelog](https://keepachangelog.com/zh-CN/1.1.0/) 格式,
版本号遵循 [语义化版本](https://semver.org/lang/zh-CN/)。

## [1.0.0] - 2026-11-21

### 新增
- `pomo start` 终端单行刷新倒计时 + 进度条(CJK 标签对齐,渲染来自 cjktable)
- `--label` 标签、`--break` 休息模式(默认 5 分钟)、结束响铃
- Ctrl+C 中断按实际时长记录,不丢失专注痕迹
- 会话 JSON 存储(临时文件 + 原子替换);`--store` 自定义路径
- `pomo stats`:今日 / 累计次数与分钟数、按标签汇总;`--json` 输出
- `--instant` 直接记录整段时长(测试 / 补录)
- 17 个单元测试;GitHub Actions 三系统 × 三 Python 版本 CI
