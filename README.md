# slow-mo-algo

把一道算法题做成一个讲解网页：字幕一句一句出来，每按一次空格演一个动作，比如数飞进算式、路线一段一段画出来、代码一个字一个字打出来。最后给出跑过验证的代码。

它是一个 Agent Skill。装进 Claude Code、Codex、GitHub Copilot 这类 AI 编程助手以后，把题目（文字、截图或链接）发给它，它按做讲解视频的流程把网页做出来。由 B 站 UP 主 [LetsLearning](https://space.bilibili.com/25488437) 根据《从0开始的C++算法课》的制作经验整理而来。

![快递站最短距离的样例：题目卡片、小地图和五条路线](docs/images/example-graph.png)

![爬楼梯的样例：写好的代码和运行结果](docs/images/example-code.png)

## 它怎么做

1. **确认题目**：把题目整理成固定格式，题目没说清的数据范围列成问题问你。这是你要确认的第 1 件事。
2. **解题**：写出解法、最慢但一定对的暴力解法和随机数据，对拍到全部一致；再挑一个小例子，画面上要画的每个数都由程序算出来。
3. **估算用量**：告诉你大约要用多少 token、多少分钟。这是你要确认的第 2 件事，之后不再打断你。
4. **逐句稿**：每一句字幕都写明数字和结论的出处。说"翻倍""指数级"这类增长的话，和"为什么这样做一定对"，都要由程序在小数据上检查过。
5. **审稿**：另起一个 agent（助手做不到时，自己当作没写过、重读一遍），只看题目和逐句稿，逐句检查对不对、新手跟不跟得上。
6. **分镜**：每一句画面上出现什么、观众看哪里、哪个东西变色。
7. **生成网页**：检查全部通过才生成。网页是一个文件，不联网也能打开。

讲解分七段：题意、直接做法、推导、常见错误、规律、写代码、测试。字幕是中文或英文；代码默认 C++，也支持 Python、Go、Java、JavaScript、TypeScript、PHP。

## 安装

到 [Releases](https://github.com/letslearn-ing/slow-mo-algo/releases) 下载最新的 `slow-mo-algo-vX.Y.Z.zip`，交给你的 AI 助手，让它照包里的 `INSTALL.md` 安装。它会把 skill 放到对的位置，检查编译器等环境，再跑一遍样例。

也可以自己解压，把 `slow-mo-algo` 文件夹（里面直接就是 `SKILL.md`）放到：

| 助手 | 所有项目都能用 | 只在一个项目里用 |
|---|---|---|
| Claude Code | `~/.claude/skills/` | `.claude/skills/` |
| OpenAI Codex | `~/.agents/skills/` | `.agents/skills/` |
| GitHub Copilot（VS Code） | `~/.copilot/skills/` | `.github/skills/` |

需要 Python 3.8 或更高版本，以及所用编程语言的编译器或运行环境（C++ 要 g++ 或 clang++）。

## 使用

把题目发给助手，说"用 slow-mo-algo 讲一下这道题"，附上题目的文字、截图或链接。做好以后用浏览器打开生成的网页：

- 空格、→ 或点击：下一个动作
- ←：退回一个动作
- P：自动演完这一句
- 右上角的按钮：深色 / 浅色

## 版本

版本号是三段数字：主版本.中版本.小版本，现在是 0.6.0。

- 小的改进和修正，改小版本号，比如 0.6.0 → 0.6.1；
- 大一点的升级，改中版本号，比如 0.6.x → 0.7.0；
- 中版本积累到一定程度，改主版本号，比如 1.0.0。

每个版本改了什么见 [CHANGELOG.md](CHANGELOG.md)。版本号写在 `skills/slow-mo-algo/SKILL.md` 的 `metadata.version`；推送 `vX.Y.Z` 标签后，GitHub Actions 会先跑检查，再打包，然后发布到 Releases。

## 仓库里有什么

- `skills/slow-mo-algo/`：skill 本体，发布的 zip 就是这个文件夹
- `tools/selftest.py`：跑两个样例（爬楼梯、快递站最短距离）的全部检查，生成样例网页到 `build/`
- `tools/package.py`：打发布用的 zip，核对版本号
- 以后做成 Claude Code 插件时，在仓库根目录加插件的配置，skill 留在 `skills/` 下不动

## 许可

- skill 本身：[MIT](LICENSE)，© 2026 LetsLearning。生成的网页里带着播放器代码，MIT 声明写在播放器代码开头，跟着网页走。
- 字体（`skills/slow-mo-algo/assets/fonts/`）不在 MIT 范围内：得意黑、Noto Sans SC、Instrument Sans、JetBrains Mono 各自用 SIL Open Font License 1.1，原样附带。

## English

slow-mo-algo is an Agent Skill that turns an algorithm problem into a self-contained web page that explains it in slow motion: one animated action per press of Space under each subtitle sentence, with code verified by running it. Subtitles in Chinese or English; code in C++ (default), Python, Go, Java, JavaScript, TypeScript or PHP. Download the zip from [Releases](https://github.com/letslearn-ing/slow-mo-algo/releases) and ask your agent to install it by following the `INSTALL.md` inside. MIT License; the bundled fonts are under the SIL Open Font License 1.1.
