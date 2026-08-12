# My Tips — 个人技巧管理

一个基于 **Python + Flet** 的桌面端个人知识/技巧管理工具，支持 Markdown 格式的内容编辑与展示。

## 功能

- **技巧管理**：新增、编辑、删除个人技巧条目
- **Markdown 渲染**：正文支持完整的 GitHub Flavored Markdown，含代码高亮、表格、引用等
- **分类筛选**：按预设分类（效率工具 / 常用技巧 / 其他）过滤条目
- **标签系统**：每条技巧支持多标签，方便检索
- **全文搜索**：按标题、正文、标签实时搜索
- **深浅主题**：一键切换深色/浅色模式
- **字体切换**：内置多款中文字体（微软雅黑、宋体、黑体、楷体、Noto Sans SC）
- **名言轮换**：侧边栏随机展示格言，可手动刷新

## 技术栈

| 层面 | 选型 |
|------|------|
| UI 框架 | [Flet](https://flet.dev) |
| 数据存储 | JSON 文件 |
| 打包工具 | [PyInstaller](https://pyinstaller.org) |
| 语言 | Python 3.10+ |

## 项目结构

```
my_tips/
├── my_tips.py          # 主程序入口
├── my_tips.json        # 技巧数据文件
├── my_settings.json    # 用户设置（主题、字体）
├── quotes.txt          # 格言语录（每行一句）
├── app.ico / app.svg   # 应用图标
├── my_tips.spec        # PyInstaller 打包配置
├── build/              # 构建中间产物
├── dist/               # 打包输出
└── .venv/              # 虚拟环境（不提交）
```

## 本地运行

```bash
# 1. 克隆仓库
git clone <repo-url>
cd my_tips

# 2. 创建并激活虚拟环境
python -m venv .venv
.venv\Scripts\activate       # Windows
# source .venv/bin/activate  # macOS / Linux

# 3. 安装依赖
pip install flet pyinstaller

# 4. 运行
python my_tips.py
```

## 打包为 EXE

```bash
pyinstaller my_tips.spec
```

输出文件在 `dist/` 目录下。

## 快捷键

| 快捷键 | 功能 |
|--------|------|
| `Ctrl + Shift + Z` | 最小化窗口 |
| `Ctrl + Shift + X` | 全屏窗口 |

## License

MIT
