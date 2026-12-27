# Poolrooms Props for Blender

用 Blender Python 脚本程序化生成的 14 件泳池主题道具：池梯、扶手转角、池沿压边、排水格栅、救生圈、门框、窗框、通风口、灯箱、标识牌、更衣凳、花洒、磨损瓷砖板。仓库里只有脚本和文档，在 Blender 里跑一遍就能得到 FBX、预览图和 `.blend`，可以直接导入 Unreal 或其他 DCC。

几何、材质、灯光、渲染、导出全部写在 `_lib/pool_lib.py` 里，每个资产只是一个几十行的脚本；改参数重跑就能得到新的变体。

## 资产（14 件，合计 29514 三角面）

| 资产 | 分组 | 尺寸 L×W×H (m) | 三角面 | 材质槽 | 枢轴 / 放置 |
| --- | --- | --- | --- | --- | --- |
| `SM_CopingTrim` | 池件 | 1.00 × 0.38 × 0.06 | 1296 | Groove, Tile_Coping | 池沿整圈；1.0 m 模块沿 X 重复，顶面高出甲板 0.055 |
| `SM_DrainGrate` | 池件 | 0.60 × 0.60 × 0.06 | 1720 | Stainless | 深池池底/池边排水点；底面 z=0 落在池底铺面 |
| `SM_HandrailBend` | 池件 | 0.69 × 0.69 × 0.92 | 3096 | Stainless | 池沿转角；转角点落在地面 z=0，两臂沿 +X/+Y 拼接直扶手 |
| `SM_LifeRing` | 池件 | 0.79 × 0.13 × 0.79 | 3164 | LifeRing_Red, LifeRing_White, MountPlate, Stainless | 池边墙面；挂板贴墙 y=0，环心 z=1.30 |
| `SM_PoolLadder` | 池件 | 0.71 × 0.56 × 1.51 | 4936 | Rubber, Stainless | 池壁；池壁面 y=0、池沿 z=0，朝 -y 伸入水中 |
| `SM_DoorFrameDouble` | 开口 | 2.40 × 0.28 × 2.90 | 2176 | Glass, Paint_White, Stainless, Tile_Threshold | 储物间/更衣室门洞；洞口底边中心为原点，墙体 y=0 |
| `SM_VentGrille` | 开口 | 1.20 × 0.60 × 0.06 | 1136 | Paint_White, Stainless | 天花通风；框中心贴天花面 z=0，本体内嵌 +z |
| `SM_WindowFrameLarge` | 开口 | 2.60 × 0.12 × 2.53 | 1680 | Glass, Groove, Paint_White, Tile_Sill | 2.6×2.4 大窗；洞口底边中心为原点，窗台标高按空间给 |
| `SM_WindowFrameSmall` | 开口 | 1.20 × 0.08 × 0.93 | 628 | Glass, Paint_White, Tile_Sill | 1.2×0.9 高窗；洞口底边中心为原点 |
| `SM_LightBox` | 灯具 | 1.20 × 0.18 × 0.11 | 1024 | Acrylic_Lit, Paint_Housing, Stainless | 天花；扩散板与天花齐平 z=0，壳体嵌入 +z（可做 RectLight 替代） |
| `SM_SignPoolRules` | 标识 | 0.60 × 0.09 × 0.90 | 2100 | Paint_Ceramic, Paint_Charcoal, Paint_LineLight, Paint_Navy, Paint_Red, Stainless | 池边墙面；板底边中心为原点，牌面距墙 0.05 |
| `SM_LockerBench` | 陈设 | 1.80 × 0.39 × 0.45 | 660 | Paint_SlatWhite, Rubber, Stainless | 更衣间地面；底面中心 z=0，沿 X 1.8 m |
| `SM_ShowerSet` | 陈设 | 0.20 × 0.38 × 1.14 | 4656 | Ceramic, Rubber, Stainless | 淋浴间墙面；墙面 y=0、地面 z=0，凸出 +y |
| `SM_TilePanelWorn` | 表面 | 2.00 × 0.04 × 2.00 | 1242 | Paint_Concrete, Tile_Alt, Tile_Dirty, Tile_Worn | 任一墙面局部替换；左下角为原点，向 +x/+z 铺 2×2 m |

机器可读版本由 `_lib/build_manifest.py` 生成：`manifest.json` / `manifest.csv`（尺寸、面数、材质槽、枢轴、放置说明）。

## 目录

```
_lib/pool_lib.py         共享库：材质 / 几何 / 灯光 / 渲染 / FBX 导出 / 命名
_lib/CONVENTIONS.md      建模约定（单位、枢轴、材质命名、面数预算、脚本骨架）
_lib/build_manifest.py   从 Logs/*.log 汇总 manifest.json / manifest.csv
_lib/validate_fbx.py     FBX 回读校验（单网格、尺寸、材质槽）
_lib/contact_sheet.ps1   把 Previews 拼成 contact_sheet.png
Scripts/aNN_*.py         一个资产一个脚本
```

运行脚本后会在仓库根目录生成下面这些产物（42 个文件，约 17.5 MB，不随仓库分发；`Meshes/`、`Previews/`、`Blend/` 已写进 `.gitignore`）：

```
Meshes/SM_*.fbx          导出结果（-Z forward / Y up，米制 1:1）
Previews/SM_*.png        Cycles 棚拍预览（1200×900）
Blend/SM_*.blend         Blender 源文件
Logs/*.log               每个脚本的运行日志
manifest.json / .csv     资产清单
contact_sheet.png        14 件道具拼版预览
```

## 用法

需要 Blender（资产在 Blender 5.3 上生成，脚本只用基础 `bpy` 接口）。

```powershell
# 重新生成某个资产（幂等，覆盖同名 FBX / PNG / blend）
& "<blender.exe>" -b --factory-startup --python "Scripts\a01_pool_ladder.py"

# 重建清单 + 拼版预览
& "<blender.exe>" -b --factory-startup --python "_lib\build_manifest.py"
powershell -ExecutionPolicy Bypass -File "_lib\contact_sheet.ps1"

# 回读校验（导入每个 FBX，对照清单的尺寸）
& "<blender.exe>" -b --factory-startup --python "_lib\validate_fbx.py"
```

清单是从 `Logs/*.log` 里每个脚本打印的 `ASSET_JSON {...}` 那一行汇总出来的，所以先跑资产脚本（输出重定向到 `Logs/`，写法见 `_lib/CONVENTIONS.md`），再重建清单和校验。

新增资产：照 `Scripts/a01_pool_ladder.py` 的骨架写，共享函数都在 `_lib/pool_lib.py`，约定见 `_lib/CONVENTIONS.md`。单件预览约 10~15 秒（Cycles CPU，56 samples）。

## 导入 UE 的材质槽

Blender 里的材质槽只是**通道占位名**（`M_Tile_*`、`M_Stainless`、`M_Paint_*`……），导入后按名字映射到自己的材质即可，不必一槽一槽新建。常用的归并方式：

| 源材质 | 建议 |
| --- | --- |
| `M_Tile_Coping` `M_Tile_Sill` `M_Tile_Threshold` `M_Tile_Alt` `M_Tile_Dirty` `M_Tile_Worn` | 复用工程里的瓷砖材质；`_Dirty` / `_Worn` 可做成参数变体 |
| `M_Stainless` `M_MountPlate` | 复用金属材质 |
| `M_Paint_White` `M_Paint_Housing` `M_Paint_SlatWhite` `M_Paint_Ceramic` `M_Paint_Concrete` `M_Paint_Charcoal` `M_Paint_Navy` `M_Paint_Red` `M_Paint_LineLight` `M_Groove` `M_LifeRing_White` `M_LifeRing_Red` | 一个可调 BaseColor 的漆面母材质 + 多个实例（Roughness 0.45） |
| `M_Glass` | 玻璃：Opacity 0.35、Roughness 0.02、Two Sided |
| `M_Acrylic_Lit` | 自发光亚克力（Emissive 3~8），灯箱位置补一盏 RectLight |
| `M_Rubber` `M_Ceramic` | 同名材质（Roughness 0.6 / 0.2） |

## 约定摘要

- 单位米、Z 向上；池面 z=0，普通地面 z=-0.35，深池底 z=-1.8
- 枢轴：落地件底面中心、墙挂件墙面 y=0、天花件天花面 z=0、池底件安装面 z=0
- 单个资产 ≤ 4000 三角面（英雄件上限 6000）；单个资产 = 1 个合并网格，多材质槽
- FBX 统一 `-Z forward / Y up / FBX_SCALE_UNITS`；UV 是 1 UV = 1 m 的盒式投射

## 隐私说明

本仓库只包含脚本和文档，**不包含任何个人数据**、账号信息或第三方工程资产。脚本里没有任何本机绝对路径；`build_manifest.py` 写进 `manifest.json` 的路径都是相对仓库根目录的；`Logs/` 由 `.gitignore` 忽略。

## License

MIT
