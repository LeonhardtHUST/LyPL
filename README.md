# 珞喻公共许可证（NoANT）1.0

[![License | LyPL-NA v1](assets/badges/license-lypl-na-v1.svg)](sources/LyPL-NA-v1-en-GB.md)　简体中文 | [English (UK)](README.en-GB.md)

The Luoyu Public Licence (NoANT) is part of the **#NoAnthropic #DeClaude** movement.

LyPL-NA v1 是一项**允许商用、具有传染性（Copyleft）的源代码可用（source-available）许可证**。它保护源码及社区贡献，排除 Anthropic, PBC 等特定主体，并限制 Claude 等受限模型对作品的使用。

[英文原始文本](sources/LyPL-NA-v1-en-GB.md) | [简体中文参考译本](sources/LyPL-NA-v1-zh-Hans.md) | [发行版下载](https://github.com/LeonhardtHUST/LyPL/releases)

*法律效力以许可证正文为准。*

## 允许使用、修改、分发和商用

符合资格的接收者无须支付许可费，可运行、研究、修改和分发作品，销售副本、产品和服务。向上游提交修改出于自愿。（第 2、3 条）

## 许可证传染性（Copyleft）

| 使用方式 | 源码交付要求 |
| --- | --- |
| 原样转发上游源码 | 转交收到的该版源码材料及必要通知；第 4.1(b) 条所列情形另行处理 |
| 分发修改版、组合作品、适用的目标代码或 AI 材料 | 沿用本许可证的同一版本，提供完整对应源码 |
| 通过网络提供修改版或组合作品的功能 | 为符合资格的外部用户提供免费取得并保存实际访问版本完整对应源码的途径 |

分发时须保留署名、通知和完整许可证，标明修改及其日期或发布版本。不得对接收者已取得的许可权利增设限制。

源码可随作品交付，也可在电子发行期间提供免费下载，实体分发时也可按规定书面承诺提供源码。随符合条件的用户设备分发程序时，须提供安装和运行修改版所需的材料及授权。（第 3、4 条）

## 排除 Anthropic 及受限模型

- **主体限制**：本许可证对 Anthropic, PBC、其他受排除主体（附录 B.7）及代表其实施的相关行为拒绝授权。失去资格的既有接收者适用第 5.1 条的有限过渡期
- **模型限制**：依本许可证取得授权的使用者，不得明知而将受限代码或适用的 AI 材料用于 Claude、Anthropic 的其他受限模型及其正式后继模型的推理或训练（含微调）。不得明知而为此向受禁止的模型服务提供材料，或请求、促使该服务调取或使用指定材料（包括已有副本）；不得故意借助工具及子智能体实施该处理
- **模型路由**：按实际调用的模型（含备用路由）判断；路由不明时采取合理预防措施，发现受禁止的处理后及时停止
- **Web 访问控制**：**建议**项目运营者在其管理的公开 Web 端点限制受排除主体及 Claude、Claude Code、Anthropic 其他相关产品和服务的访问

贡献者对自己实施或安排的模型使用负责，维护者自行决定接纳哪些贡献。详见第 5 条及[智能体策略范本](sources/LyPL-NA-v1-zh-Hans.md#a3-智能体策略范本)。

## 社区贡献保护

掌管公开源码渠道的维护者接纳社区贡献前，须提供存续承诺。项目经该渠道公开发布含该贡献的版本后，如果决定撤下最后一个公开源码渠道，须先给符合资格的接收者实际机会，保存规定的源码、已公开贡献和署名记录，并履行期限内收到的有效请求。（第 3.6 条、附录 B.22）

## 许可分类和兼容性

排除特定主体不符合开放源代码促进会[《开放源代码定义》第 5 项](https://opensource.org/osd)，故 LyPL-NA v1 不符合 OSI 的开源许可证标准，也不符合自由软件基金会的自由软件定义。

LyPL-NA v1 与 GNU GPLv2、GNU GPLv3、GNU AGPLv3 不兼容，因为这些许可证禁止附加主体和用途限制。相互独立的作品仍可按各自许可聚合分发。

## 在项目中采用

1. 确定许可范围和版本。SPDX 自定义标识符：`LicenseRef-LyPL-NA-1.0`
2. 随作品提供完整的[英文原文](sources/LyPL-NA-v1-en-GB.md)，按[附录 A.2](sources/LyPL-NA-v1-zh-Hans.md#a2-项目-notice-范本)填写项目通知
3. 按需使用 [Licence 或 License 徽章](docs/badges.md) 及[智能体策略范本](sources/LyPL-NA-v1-zh-Hans.md#a3-智能体策略范本)

### 许可证徽章

选用以下任意样式，两种拼写均标示 LyPL-NA v1。图片 URL 可直接用于 Markdown，点击徽章可查看[英文准据文本](https://github.com/LeonhardtHUST/LyPL/blob/v1.0/sources/LyPL-NA-v1-en-GB.md)。也可在 [徽章指南](docs/badges.md) 中复制完整 Markdown 或下载静态 SVG。

| 样式 | 拼写 | 徽章预览 | 图片 URL |
| --- | --- | --- | --- |
| `flat` | Licence | [![Licence: LyPL-NA v1](https://img.shields.io/badge/Licence-LyPL--NA%20v1-165e65?style=flat&labelColor=424854)](https://github.com/LeonhardtHUST/LyPL/blob/v1.0/sources/LyPL-NA-v1-en-GB.md) | `https://img.shields.io/badge/Licence-LyPL--NA%20v1-165e65?style=flat&labelColor=424854` |
| `flat` | License | [![License: LyPL-NA v1](https://img.shields.io/badge/License-LyPL--NA%20v1-165e65?style=flat&labelColor=424854)](https://github.com/LeonhardtHUST/LyPL/blob/v1.0/sources/LyPL-NA-v1-en-GB.md) | `https://img.shields.io/badge/License-LyPL--NA%20v1-165e65?style=flat&labelColor=424854` |
| `flat-square` | Licence | [![Licence: LyPL-NA v1](https://img.shields.io/badge/Licence-LyPL--NA%20v1-165e65?style=flat-square&labelColor=424854)](https://github.com/LeonhardtHUST/LyPL/blob/v1.0/sources/LyPL-NA-v1-en-GB.md) | `https://img.shields.io/badge/Licence-LyPL--NA%20v1-165e65?style=flat-square&labelColor=424854` |
| `flat-square` | License | [![License: LyPL-NA v1](https://img.shields.io/badge/License-LyPL--NA%20v1-165e65?style=flat-square&labelColor=424854)](https://github.com/LeonhardtHUST/LyPL/blob/v1.0/sources/LyPL-NA-v1-en-GB.md) | `https://img.shields.io/badge/License-LyPL--NA%20v1-165e65?style=flat-square&labelColor=424854` |
| `plastic` | Licence | [![Licence: LyPL-NA v1](https://img.shields.io/badge/Licence-LyPL--NA%20v1-165e65?style=plastic&labelColor=424854)](https://github.com/LeonhardtHUST/LyPL/blob/v1.0/sources/LyPL-NA-v1-en-GB.md) | `https://img.shields.io/badge/Licence-LyPL--NA%20v1-165e65?style=plastic&labelColor=424854` |
| `plastic` | License | [![License: LyPL-NA v1](https://img.shields.io/badge/License-LyPL--NA%20v1-165e65?style=plastic&labelColor=424854)](https://github.com/LeonhardtHUST/LyPL/blob/v1.0/sources/LyPL-NA-v1-en-GB.md) | `https://img.shields.io/badge/License-LyPL--NA%20v1-165e65?style=plastic&labelColor=424854` |
| `for-the-badge` | Licence | [![Licence: LyPL-NA v1](https://img.shields.io/badge/Licence-LyPL--NA%20v1-165e65?style=for-the-badge&labelColor=424854)](https://github.com/LeonhardtHUST/LyPL/blob/v1.0/sources/LyPL-NA-v1-en-GB.md) | `https://img.shields.io/badge/Licence-LyPL--NA%20v1-165e65?style=for-the-badge&labelColor=424854` |
| `for-the-badge` | License | [![License: LyPL-NA v1](https://img.shields.io/badge/License-LyPL--NA%20v1-165e65?style=for-the-badge&labelColor=424854)](https://github.com/LeonhardtHUST/LyPL/blob/v1.0/sources/LyPL-NA-v1-en-GB.md) | `https://img.shields.io/badge/License-LyPL--NA%20v1-165e65?style=for-the-badge&labelColor=424854` |
| `social` | Licence | [![Licence: LyPL-NA v1](https://img.shields.io/badge/Licence-LyPL--NA%20v1-165e65?style=social&labelColor=424854)](https://github.com/LeonhardtHUST/LyPL/blob/v1.0/sources/LyPL-NA-v1-en-GB.md) | `https://img.shields.io/badge/Licence-LyPL--NA%20v1-165e65?style=social&labelColor=424854` |
| `social` | License | [![License: LyPL-NA v1](https://img.shields.io/badge/License-LyPL--NA%20v1-165e65?style=social&labelColor=424854)](https://github.com/LeonhardtHUST/LyPL/blob/v1.0/sources/LyPL-NA-v1-en-GB.md) | `https://img.shields.io/badge/License-LyPL--NA%20v1-165e65?style=social&labelColor=424854` |

### 下载许可证

在项目根目录执行下列任意一种下载命令。纯文本保存为 `LICENSE`，Markdown 保存为 `LICENSE.md`；两者均为常见的仓库许可证文件命名方式，参见 [GitHub 许可证文件指南](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/licensing-a-repository)。

**Linux / macOS**

```bash
# 纯文本
curl -fsSL https://github.com/LeonhardtHUST/LyPL/releases/latest/download/LyPL-NA-v1-en-GB.txt -o LICENSE

# 或者，Markdown
curl -fsSL https://github.com/LeonhardtHUST/LyPL/releases/latest/download/LyPL-NA-v1-en-GB.md -o LICENSE.md
```

**Windows（PowerShell）**

```powershell
# 纯文本
Invoke-WebRequest -UseBasicParsing -Uri "https://github.com/LeonhardtHUST/LyPL/releases/latest/download/LyPL-NA-v1-en-GB.txt" -OutFile LICENSE

# 或者，Markdown
Invoke-WebRequest -UseBasicParsing -Uri "https://github.com/LeonhardtHUST/LyPL/releases/latest/download/LyPL-NA-v1-en-GB.md" -OutFile LICENSE.md
```

下载后，在项目通知中注明实际采用的许可证版本。如需固定 v1.0，将 URL 中的 `/latest/download/` 换为 `/download/v1.0/`。

任何人均可原样复制、分发完整的许可证文档；格式转换、参考翻译及修订建议见 D.1 至 D.6。许可终止、专利请求与担保规定见第 6 至 10 条。

维护本仓库：[发布清单](docs/RELEASING.md) | [智能体工作说明](AGENTS.md)

## 仓库工具的许可

本仓库自有发布与格式转换工具采用 [LyPL-NA v1](LICENSE.md)，适用范围见 [NOTICE.md](NOTICE.md)。许可证文档本身的复制、分发与修改适用准据文本 D.1–D.6。
