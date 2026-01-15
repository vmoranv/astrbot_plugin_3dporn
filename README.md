# 3D-Porn.co AstrBot 插件

一个用于查询 3D-Porn.co 网站视频信息的 AstrBot 插件。

## 功能特性

- 🎬 **视频信息查询**: 获取视频详细信息，包括标题、观看量、评分、艺术家、标签等
- 🔍 **视频搜索**: 支持关键词搜索视频
- 🏷️ **标签浏览**: 查看所有标签及标签下的视频
- 🎨 **艺术家查询**: 浏览艺术家列表及其作品
- 👤 **角色查询**: 浏览角色列表及相关视频
- 🔒 **图片打码**: 支持对返回的缩略图进行多级别打码处理
- 🌐 **代理支持**: 支持配置 HTTP/HTTPS/SOCKS5 代理

## 安装

1. 将此插件目录复制到 AstrBot 的插件目录下
2. 重启 AstrBot 或在管理面板中启用插件
3. 插件会自动安装所需依赖

## 配置

在插件配置中可以设置：

| 配置项 | 类型 | 默认值 | 说明 |
|--------|------|--------|------|
| `proxy` | string | "" | 代理地址，如 `http://127.0.0.1:7890` |
| `mosaic_level` | string | "none" | 图片打码级别 |
| `timeout` | int | 30 | 网络请求超时时间（秒）|

### 打码级别

| 级别 | 说明 |
|------|------|
| `none` | 无打码 - 显示原图 |
| `light` | 轻度打码 - 略微模糊 |
| `medium` | 中度打码 - 明显模糊 |
| `heavy` | 重度打码 - 高度模糊 |
| `extreme` | 极度打码 - 完全模糊 |

## 命令列表

### 视频相关

| 命令 | 说明 | 示例 |
|------|------|------|
| `/3dp <视频ID>` | 获取视频详细信息 | `/3dp abc123` |
| `/3dp_recent [页码]` | 获取最新视频列表 | `/3dp_recent 2` |
| `/3dp_search <关键词> [页码]` | 搜索视频 | `/3dp_search overwatch` |

### 标签相关

| 命令 | 说明 | 示例 |
|------|------|------|
| `/3dp_tags` | 获取所有标签列表 | `/3dp_tags` |
| `/3dp_tag <标签slug> [页码]` | 获取标签下的视频 | `/3dp_tag milf 2` |

### 艺术家相关

| 命令 | 说明 | 示例 |
|------|------|------|
| `/3dp_artists` | 获取所有艺术家列表 | `/3dp_artists` |
| `/3dp_artist <艺术家slug> [页码]` | 获取艺术家的视频 | `/3dp_artist pixel3d` |

### 角色相关

| 命令 | 说明 | 示例 |
|------|------|------|
| `/3dp_characters` | 获取所有角色列表 | `/3dp_characters` |
| `/3dp_character <角色slug> [页码]` | 获取角色的视频 | `/3dp_character mercy` |

### 配置相关

| 命令 | 说明 | 示例 |
|------|------|------|
| `/3dp_mosaic [级别]` | 查看/设置打码级别 | `/3dp_mosaic medium` |
| `/3dp_proxy [地址]` | 查看/设置代理 | `/3dp_proxy http://127.0.0.1:7890` |
| `/3dp_status` | 查看插件状态 | `/3dp_status` |
| `/3dp_clear_cache` | 清理缓存 | `/3dp_clear_cache` |

## 使用示例

```
用户: /3dp_recent
机器人: 📋 最新视频 (第1页) (共 10 个)

1. Video Title Here [04:48] 👁️8435
   ID: video-id-here
2. Another Video [03:52] 👁️5234
   ID: another-id
...

用户: /3dp video-id-here
机器人: 🎬 Video Title Here

🔗 链接: https://3d-porn.co/video/video-id-here/
👁️ 观看: 8,435
👍 评分: 90%
🎨 艺术家: Pixel3D
📅 发布: November 29, 2025
🏷️ 标签: Tag1, Tag2, Tag3
```

## 技术架构

```
astrbot_plugin_3dporn/
├── main.py              # 插件主文件
├── metadata.yaml        # 插件元数据
├── requirements.txt     # 依赖列表
├── _conf_schema.json    # 配置 Schema
├── README.md           # 说明文档
└── modules/
    ├── __init__.py     # 模块初始化
    ├── api.py          # API 客户端核心
    ├── consts.py       # 常量和正则表达式
    ├── errors.py       # 错误定义
    └── image_utils.py  # 图片处理工具
```

## 依赖

- `aiohttp>=3.8.0` - 异步 HTTP 客户端
- `beautifulsoup4>=4.12.0` - HTML 解析
- `lxml>=4.9.0` - 快速 XML/HTML 解析器
- `Pillow>=9.0.0` - 图片处理

## 注意事项

1. 本插件仅供学习和研究使用
2. 请遵守目标网站的使用条款
3. 建议在需要时配置代理以保证访问稳定性
4. 缓存文件会在插件销毁时自动清理

## 许可证

MIT License
