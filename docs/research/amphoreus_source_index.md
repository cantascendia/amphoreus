# 翁法罗斯资料索引

> 检索日期：2026-05-05  
> 用途：为本项目的 lore、persona、tick 规则与 narrator 风格提供可核对来源。  
> 边界：本目录只保存摘要、链接、核对点与极短术语；不保存游戏全文、对白全文、任务全文、解包文本或泄露内容。

## 来源分级

| 等级 | 来源 | 用法 |
|---|---|---|
| A | HoYoverse / HoYoLAB / 米游社 / 官方视频 / 官方更新公告 | 设定名词、角色称号、版本范围、官方叙述优先采用 |
| B | Honkai: Star Rail Wiki / 中文 Fandom / BWIKI | 用于交叉核对任务、角色、火种、泰坦、地点、版本变更 |
| C | 玩家整理、论坛长文、视频考据 | 只作为线索，不直接写入正典，必须回查 A/B 来源 |
| 禁用 | 泄露站、完整解包文本、未经授权的全对白搬运 | 不进入仓库；只允许用户自行游玩后做极短事实笔记 |

## 官方与准官方入口

| 主题 | 链接 | 备注 |
|---|---|---|
| 3.0 版本与翁法罗斯篇章范围 | https://blog.playstation.com/2025/01/13/20250114-honkaistarrail/ | HSR 团队说明：翁法罗斯主线横跨 3.0-3.7，共八个版本，是当时最大主线篇章 |
| HoYoLAB 文章镜像：Tales of the Chrysos Heirs | https://honkai-star-rail.fandom.com/wiki/HoYoLAB/Articles/Amphoreus_Chapter_%EF%BD%9C_Tales_of_the_Chrysos_Heirs | 记录黑潮、黄金裔使命、刻法勒神谕、火种试炼等官方文章内容 |
| 黄金史诗 PV：Amphoreus' Saga of Heroes | https://honkai-star-rail.fandom.com/wiki/Chrysos_Heirs | Wiki 页列出对应官方 PV 与 HoYoLAB 文章引用 |
| 太古颂歌 PV：Of Titans and the Mortal Realms | https://honkai-star-rail.fandom.com/wiki/Titans | Wiki 页列出泰坦相关官方 PV 与条目来源 |

## Wiki 与资料库入口

| 主题 | 链接 | 可核对内容 |
|---|---|---|
| Amphoreus / 翁法罗斯总览 | https://honkai-star-rail.fandom.com/wiki/Amphoreus | 世界定位、任务章节、地点、版本变更、实验真相 |
| 中文 Fandom：翁法罗斯 | https://honkai-star-rail.fandom.com/zh/wiki/%E7%BF%81%E6%B3%95%E7%BE%85%E6%96%AF?variant=zh-sg | 中文名、中文任务名、中文视频名 |
| BWIKI：翁法罗斯整合页 | https://wiki.biligame.com/sr/%E6%98%9F%E5%AE%BF%E4%B9%8B%E5%A3%B0 | 中文整合较全，适合核对黄金裔使命、信号 ID、角色称号、地点 |
| Chrysos Heirs / 黄金裔 | https://honkai-star-rail.fandom.com/wiki/Chrysos_Heirs | 黄金裔定义、最终轮回状态、HoYoLAB 与 PV 引用 |
| 中文 Fandom：黄金裔 | https://honkai-star-rail.fandom.com/zh/wiki/%E9%BB%84%E9%87%91%E8%A3%94?variant=zh-sg | 中文称号与词源线索 |
| Titans / 泰坦 | https://honkai-star-rail.fandom.com/wiki/Titans | 泰坦定义、十二泰坦、命途模拟线索 |
| Coreflames / 火种 | https://honkai-star-rail.fandom.com/wiki/Coreflames | 火种-泰坦-黄金裔对应关系，区分不同永劫回归 |
| Demigod / 半神 | https://honkai-star-rail.fandom.com/wiki/Demigod | 火种试炼、半神、再创世后神权转化 |
| Heroic Saga of Flame-Chase | https://honkai-star-rail.fandom.com/wiki/Heroic_Saga_of_Flame-Chase | 翁法罗斯开拓任务章节入口 |

## 任务章节核对入口

这些章节名来自 Wiki 总览，后续核对剧情时间线时应逐章补事实摘要，不搬运正文。

| 顺序 | 英文任务章 | 项目用途 |
|---|---|---|
| 1 | Heroic Saga of Flame-Chase | 逐火之旅、奥赫玛、初始黄金裔 |
| 2 | Light Slips the Gate, Shadow Greets the Throne | 雅努萨波利斯、门径、王座与阴影线索 |
| 3 | Through the Petals in the Land of Repose | 冥河、遐蝶、死亡神权 |
| 4 | The Fall at Dawn's Rise | 晨昏、风堇、天空线索 |
| 5 | For the Sun is Set to Die | 白厄、负世、太阳坠落主题 |
| 6 | Before Their Deaths | 末日前置、黄金裔牺牲与回收火种 |
| 7 | Back to Earth in Evernight | 长夜月、丹恒·腾荒、大地与岁月 |
| 8 | As Tomorrow Became Yesterday | 实验真相、记忆区、3.7 后状态 |

## 后续采集规则

1. 新资料先进入 `docs/research/`，以摘要、链接和核对项保存。
2. 只有经过 A/B 来源交叉核对的事实，才迁移到 `lore/` 或 `characters/`。
3. 对话、读物、任务文本只能记录“发生了什么”和“影响了什么”，不要存原文全文。
4. 如果需要核对游戏内文本，优先用用户游玩截图或手动摘录的短句；不写解包脚本，不批量读取游戏资源。
5. 每条争议设定必须标注“来源等级”和“待核对状态”。
