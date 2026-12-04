---
name: 视频文案提取
description: |
  视频文案提取专家(FunASR SenseVoice-Small 中文转录,CPU 高速,自带标点,无需 API Key)。支持 微信视频号 / 抖音 / 小红书 / B站 / YouTube / 本地视频,把视频人声一键转成"分段小标题 + 段落级时间戳"的逐字稿文案。**核心交付为「整理优化版」**(补标点+合并碎句+修正识别错误+语义化小标题+对照表),原始逐字稿仅作内部素材与对照存档,不向用户全文展示。全程在用户电脑后台运行(headless),不弹窗、不要求登录视频网站,离线零成本。
  触发场景:
  - 用户说"出文案"、"视频文案"、"提取文案"、"文案提取"、"视频文案提取"
  - 用户说"出逐字稿"、"提取逐字稿"、"转文字"、"视频转文字"
  - 用户说"听写视频"、"视频字幕"
  - 用户使用 /video-transcript 命令
  - **用户贴一个视频链接(微信视频号/抖音/小红书/B站/YouTube)→ 直接开始转录,不询问意图**
  - 只有用户明确说"只下载"、"保存MP4"、"下载视频不用转录"时,才走纯下载流程
allowed-tools: Read, Write, Edit, Bash, Glob, Grep
user-invocable: true
---

# 视频文案提取专家

> 输入视频链接或本地路径 → 自动探测 → 后台下载 → 提音频 → FunASR 转录 → 严格逐字稿(stdout + 落盘)

## 阶段 0 · 定位 skill 根目录(第一件事)

被触发时你必须先定位自己,跑这段:

```bash
VT_HOME="$(
  for d in "$HOME/.workbuddy/skills/video-transcript" \
           "$HOME/.agents/skills/video-transcript" \
           "$HOME/.Codex/skills/video-transcript" \
           "$HOME/.codex/skills/video-transcript" \
           "$HOME/.claude/skills/video-transcript" \
           "$(pwd)/.Codex/skills/video-transcript" \
           "$(pwd)/.claude/skills/video-transcript" \
           "$(pwd)/skills/video-transcript" \
           "$HOME/.Codex/plugins/video-transcript/video-transcript" \
           "$HOME/.claude/plugins/video-transcript/video-transcript"; do
    [ -f "$d/SKILL.md" ] && echo "$d" && break
  done
)"
export VT_HOME
echo "VT_HOME=$VT_HOME"
```

如果输出为空,说明 skill 安装位置非标准。让用户给出路径,然后手工 `export VT_HOME=<路径>`。
之后**所有命令**都通过 `"$VT_HOME/scripts/transcript.py"`,不要用相对路径或绝对路径硬编码。

## 阶段 1 · 意图分流(贴链接 = 直接转录,不问)

**默认规则:用户贴视频链接 → 直接进入转录流程,不需要询问。**

只有在以下情况才需要询问或分流:
- 用户明确说"只下载"、"下载视频"、"保存MP4"、"不用转录" → 走纯下载,调用 `video-download`
- 用户只说"处理这个视频"但**没有附链接** → 问用户要链接

| 用户行为 | 处理 |
|---|---|
| 贴视频链接(视频号/抖音/小红书/B站/YouTube),无其他说明 | **直接进入转录流程(阶段 3),不问** |
| 贴链接 + 说"文案/逐字稿/转文字" | 直接进入转录流程 |
| 明确说"只下载"、"保存MP4"、"不用转录" | 走纯下载(见下方) |
| 只说"处理视频"但没附链接 | 问用户要链接 |

仅下载时,定位并调用 `video-download`:

```bash
VD_HOME="$(
  for d in "$HOME/.workbuddy/skills/video-download" \
           "$HOME/.agents/skills/video-download" \
           "$HOME/.Codex/skills/video-download" \
           "$HOME/.codex/skills/video-download" \
           "$HOME/.claude/skills/video-download" \
           "$(pwd)/skills/video-download"; do
    [ -f "$d/SKILL.md" ] && echo "$d" && break
  done
)"
export VD_HOME
echo "VD_HOME=$VD_HOME"
python3 "$VD_HOME/scripts/download_video.py" "<URL或本地路径>" --json
```

仅下载完成后,按 `video-download` 的验收标准返回 durable MP4 路径、metadata 路径、时长、分辨率、视频/音频编码和文件大小;不要再进入转录流程。

## 阶段 2 · 依赖体检(首次/可疑时)

> **已验证过且环境没变化的,跳过体检直接跑转录。** 体检只在首次使用、换电脑、报错时做。

第一次跑或者遇到报错时,先做体检:

```bash
python3 "$VT_HOME/scripts/transcript.py" --doctor
```

如果有 ✗ 项,告诉用户:
- 缺 ffmpeg / playwright / chromium / API Key 等 → 跑一键安装向导:
  ```bash
  bash "$VT_HOME/install.sh"
  ```
- 体检全 ✓ 才进入阶段 3。

## 阶段 3 · 触发方式与执行

> 运行环境提示:WorkBuddy 中请用隔离 venv 的 python 执行(已装 funasr/playwright):
> `/Users/superhuang/.workbuddy/binaries/python/envs/default/bin/python "$VT_HOME/scripts/transcript.py"`

**用户给了视频链接(URL 或本地路径)就直接跑,不需要等确认:**

```bash
python3 "$VT_HOME/scripts/transcript.py" "<URL或本地路径>"
```

唯一引擎:**FunASR SenseVoice-Small**(中文最优,CPU 高速,自带标点)。

支持的输入:
- B 站:`https://www.bilibili.com/video/BVxxx` 或 `b23.tv/xxx` 短链
- 抖音:`https://www.douyin.com/video/xxx`、`v.douyin.com/xxx`、`douyin.com/jingxuan?modal_id=xxx`
- 小红书:`xiaohongshu.com/discovery/item/xxx`、`xiaohongshu.com/explore/xxx`、`xhslink.com/xxx`
- YouTube:`youtube.com/watch?v=xxx`、`youtu.be/xxx`
- 微信视频号:`https://weixin.qq.com/sph/xxx`、`channels.weixin.qq.com/finder-preview/pages/sph?id=xxx`
- 本地视频文件路径

脚本自动:
0. **探测** — 启动 headless 浏览器,拿标题、时长、视频/音频直链;打印 📊 评估表 + 预估耗时
