# DramaTalk 商城展示图

在支持本地插件的 Codex 桌面端使用。每款壁纸交付活动 PNG 和商店 JPG。优先直接使用清晰素材，常规修复后仍影响质量时才高清重绘。

## 直接说需求 · 1.1.0

选中插件后，可以上传图片、粘贴图片、提供本机有权限读取的目录，也可同时使用两种来源。无需记字母。

- “这张做壁纸，只要商店图。”
- “第一张做气泡，第二张做礼物，第三张做资料卡片。”
- “把 D:/素材/座驾 下的图片全部做成座驾图，保留子目录。”
- “W-壁纸”“E 座驾”“麦位框”“铭牌”都可用。

自然语言由助手理解，脚本接收类别和本地可读的图片或目录。若宿主只提供缩略图且无法获取原件，请使用文件附件或可读路径。

## 免 Git 安装

将以下请求粘贴到 Codex。仓库公开，安装无需 GitHub 账号。

```text
请下载 https://codeload.github.com/waynelynn07/dramatalk-skills/zip/refs/heads/main 并解压到用户目录下独立的长期目录。检查插件清单和脚本后，在包含 .agents 的解压根目录运行 codex plugin marketplace add . 和 codex plugin add dramatalk@dramatalk-market，再运行 codex plugin list -m dramatalk-market 确认启用。不要安装 Git，不要覆盖已有文件。检查 Python 3 和 Pillow 是否可用。
```

保留解压目录。安装后新开会话，在支持插件的输入框输入 @，选择 DramaTalk 商城展示图，附上素材并发送字母。也可以用自然语言指定插件和物料类别。

| 代码 | 物料 | 输出 |
|---|---|---|
| W | 壁纸 | 250×160 PNG + 328×460 JPG |
| E | 座驾 | 250×160 PNG |
| B | 气泡 | 250×160 PNG |
| C | 资料卡 | 270×172 PNG |
| M | 麦位框 | 250×160 PNG |
| N | 铭牌 | 250×160 PNG |
| G | 礼物 | 600×600 PNG |

自动排版脚本使用 Python 3 与 Pillow。高清重绘需宿主提供图像编辑能力。独立 Skill 仍可从 [dramatalk-preview](./dramatalk-preview) 安装，两种方式任选其一。
