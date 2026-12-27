# Poolrooms SourceAssets 约定（Blender 侧）

本目录只放 **Blender 生成、供 UE 导入的静态网格源资产**，不依赖任何 UE 工程。

```
<仓库根目录>/
  _lib/pool_lib.py     共享库（材质 / 几何 / 灯光 / 渲染 / FBX / 命名）
  _lib/CONVENTIONS.md  本文件
  Scripts/aNN_<name>.py  每个资产一个脚本
  Meshes/SM_<Name>.fbx
  Previews/SM_<Name>.png
  Blend/SM_<Name>.blend
  Logs/<name>.log
```

## 单位与坐标
- 单位 **米**，Z 轴向上，`P.reset()` 已设 metric。
- 池面 `z=0`；普通地面 `z=-0.35`；深池底 `z=-1.8`；网格单元 4 m。
- 门洞 / 窗洞宽高按真实尺寸（门 2.4×2.9 m 洞口、大窗 2.6×2.4、高窗 1.2×0.9）。
- **枢轴约定**（写进 `finalize(notes=...)`）：
  - 落地件：底面中心 `z=0`；
  - 墙挂件：**墙面 y=0**、物件朝 +y 凸出，枢轴在墙面上的基准点（底边中心或洞口中线）；
  - 天花件：**天花面 z=0**，主体向上（+z）嵌进楼板，可见面在 z=0 附近；
  - 水面/池底件：安装面 `z=0`，朝 -z 延伸。

## 材质
一律用 `pool_lib` 里的工厂函数，名称写入 manifest，UE 侧会据此套用已有材质：
`P.mat_tile(...)` 陶瓷砖、`P.mat_steel("M_Stainless")` 不锈钢、`P.mat_paint("M_Paint_White", ...)` 漆面、
`P.mat_emit(...)` 亚克力发光、`P.mat_glass()` 玻璃、`P._bsdf("M_Rubber", P.RUBBER, 0.62)` 橡胶。
调色板常量：`CREAM CREAM_D GROUT AQUA AQUA_D WHITE_PAINT BLUE_PAINT RED_PAINT STEEL CHROME RUBBER ACRYLIC`。
新增材质必须是 `M_` 前缀 + 英文驼峰，并在 `notes` 里说明用途。

## 质量红线
- 单个资产 ≤ **4000 三角面**（英雄件上限 6000；`finalize` 会打印 tris，超了要减 bevel/segs/管道段数）。
- 单个资产 = **1 个 joined 网格**（`finalize(join_parts=True)`），多材质槽允许。
- 硬表面细节优先：倒角 `bevel=0.003~0.006, segs=2`，圆形 24~48 段，管道 `tube_segs=16`。
- 不许悬空/穿插错误：法兰、螺丝、支架要与主体接触。
- Preview **必须自己看一眼**：主体完整不裁切、能看出是什么、背景不是全黑。

## 运行方式
```powershell
& "<blender.exe>" -b --factory-startup `
  --python "<绝对路径>\Scripts\a05_door_frame.py" *> "<绝对路径>\Logs\a05.log"
```
日志里必须出现一行 `ASSET_JSON {...}`；出现 `Traceback` 就是失败，改脚本重跑。
预览（Cycles CPU 56 samples, 1200×900）单件约 10~15 秒。

## 脚本骨架
```python
import sys, os
sys.path.append(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "_lib"))
import pool_lib as P

P.reset(samples=56)
steel = P.mat_steel("M_Stainless")
tile  = P.mat_tile("M_Tile_Cream")

parts = []
parts.append(P.box("post", 0.08, 0.08, 2.4, (0, 0, 0), steel, bevel=0.004))
# ... 更多零件 ...

P.finalize("SM_Thing", parts, tags=["pool", "metal"],
           notes="pivot: wall face y=0, bottom centre; 2.4 m tall", floor_z=0.0)
```
`finalize` 自动做：命名补 `SM_` 前缀、盒式 UV 投射（1 UV 单位 = 1 m）、n-gon 三角化、
FBX 导出（UE 方向：-Z forward / Y up，FBX_SCALE_UNITS）、存 .blend、棚拍渲染、打印 JSON。
