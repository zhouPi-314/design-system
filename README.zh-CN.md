# Design System

[English](README.md) | [简体中文](README.zh-CN.md)

[![CI](https://github.com/zhouPi-314/design-system/actions/workflows/ci.yml/badge.svg)](https://github.com/zhouPi-314/design-system/actions/workflows/ci.yml)
[![MIT License](https://img.shields.io/github/license/zhouPi-314/design-system)](LICENSE)
[![Version](https://img.shields.io/badge/version-1.1.0-blue)](https://github.com/zhouPi-314/design-system/releases)
[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Node.js](https://img.shields.io/badge/Node.js-18%2B-339933?logo=node.js&logoColor=white)](https://nodejs.org/)

一个可移植的设计系统工具包，覆盖设计令牌架构、组件规范与基于令牌驱动的 HTML 演示文稿生成。

## 主要能力

- 三层令牌结构：Primitive → Semantic → Component
- CSS 变量生成与硬编码视觉值检查
- 品牌规范、设计令牌和演示文稿目录脚手架
- 基于 BM25 的幻灯片模式搜索与上下文推荐
- 基于令牌生成 HTML 幻灯片，支持 Chart.js、键盘导航和减少动态效果
- 大部分脚本零第三方依赖，可跨平台运行

## 快速开始

环境要求：Python 3.10+、Node.js 18+。

```bash
python scripts/init-project.py --project-root .
node scripts/generate-tokens.cjs --config assets/design-tokens.json -o assets/design-tokens.css
node scripts/validate-tokens.cjs --dir src/
python scripts/generate-slide.py --demo --project-root .
```

初始化后会生成：

```text
docs/brand-guidelines.md
assets/design-tokens.json
assets/design-tokens.css
assets/css/slide-animations.css
assets/designs/slides/
```

## 主要脚本

| 脚本 | 用途 |
| --- | --- |
| `init-project.py` | 初始化完整项目资产 |
| `generate-tokens.cjs` | 从 JSON 令牌生成 CSS |
| `validate-tokens.cjs` | 检查硬编码颜色、字号等 |
| `search-slides.py` | 搜索幻灯片策略与版式 |
| `generate-slide.py` | 生成演示或 JSON 驱动的 HTML 演示文稿 |
| `slide-token-validator.py` | 校验幻灯片令牌合规性 |
| `fetch-background.py` | 解析或下载可选背景图 |
| `embed-tokens.cjs` | 将令牌嵌入独立 HTML |

详细命令见[使用说明](docs/USAGE.md)与[配置说明](docs/CONFIGURATION.md)。

## 项目集成

脚本默认以当前项目根目录为基准。若从其他目录调用，请传 `--project-root`，或设置 `DESIGN_SYSTEM_PROJECT_ROOT`。

```powershell
$env:DESIGN_SYSTEM_PROJECT_ROOT = "D:\work\my-site"
python scripts/generate-slide.py --json deck.json --project-root $env:DESIGN_SYSTEM_PROJECT_ROOT
```

作为技能安装时，请保持 `SKILL.md`、`references/`、`scripts/`、`data/`、`templates/` 位于同一技能目录。

## 测试

```bash
python -m pip install pytest
python -m pytest -q scripts/tests
```

CI 会验证 Python、Node.js 环境并运行 Python 回归测试。

## 重要声明

使用前请阅读[重要声明](docs/IMPORTANT-NOTICE.md)。生成的演示文稿可能从 CDN 加载 Chart.js 与 Google Fonts，可选背景图功能会访问第三方服务。发布设计或演示前，请自行核实第三方授权、服务条款、品牌权利与内容事实。

## 许可证

本项目采用 [MIT License](LICENSE)，Copyright © 2026 zhouPi-314 and contributors。原始技能元数据将 `claudekit` 标记为作者，相关署名保留在 [NOTICE.md](NOTICE.md)。
