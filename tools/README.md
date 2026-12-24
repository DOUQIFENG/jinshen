# 《金身》制作说明

`web/` 是游戏本身，`tools/` 重做素材，`test/` 自动试玩。所有命令都在项目根目录运行。

## 代码（`web/`）

| 文件 | 管什么 |
|---|---|
| `main.js` | 流程：菜单、剧情、两场打斗、收尾、教学提示、画质自适应 |
| `fight.js` | 打斗规则：主角状态、伤害、顿帧、碎壳、跪倒、拔头、投掷 |
| `hero.js` `rig.js` | 主角骨骼、动作关键帧（`CLIPS`）、手脚 IK |
| `statue.js` | 金刚像的关节、招式和判定时间 |
| `front.js` | 开始界面：标题、主菜单、选章、设置、怎么打、暂停 |
| `opt.js` | 设置存取，画质、光影、帧率换算成具体数字 |
| `story.js` | 开头六个镜头、结尾三个镜头，配角动作 |
| `world.js` | 场景、积雪、塌楼 |
| `ch2.js` | 第二章的流程，继承 `main.js` 里的 `Game`；网址带 `#c2` 才载入 |
| `fight2.js` | 群战规则：木鱼点、围圈、出棍、接棍、拎人、叠罗汉 |
| `crew.js` | 十八个铜人和敲木鱼的和尚：骨骼、姿势表、棍子、碎壳 |
| `hall.js` `mirror.js` | 铜人堂的场景和灯、铜镜 |
| `story2.js` | 第二章的过场 |
| `tune.js` | 盯着帧率自动降、升画质 |
| `pipe.js` `fx.js` `cam.js` `phys.js` `strands.js` `snd.js` `ui.js` | 后期、粒子、镜头、碎块物理、毛发和红绳、声音、界面和输入 |
| `assets/x/` `assets/s/` | AVIF 贴图；手机用的减面模型和半尺寸贴图 |

## 环境

- Python：`pip install bpy numpy scipy scikit-image trimesh manifold3d xatlas fast_simplification fonttools brotli lameenc pillow`
- 编译：`gcc -O3 -march=native -ffast-math -fopenmp -shared -fPIC tools/sdf.c -o build/libsdf.so -lm`，`tools/pano.c` 同样编成 `build/libpano.so`
- 字体：`npm pack @fontsource/noto-serif-sc@5` 解到 `npm/f/nss/`；标题和匾额用 `@fontsource/ma-shan-zheng`、`@fontsource/zhi-mang-xing`

## 重做素材

```
python tools/demon_build.py 2048          主角：低模、蒙皮、贴图
python tools/statue_build.py body         金刚像身子，再跑一次 head
python tools/atlas_build.py props         道具，再跑一次 people 是配角
python tools/tiles_build.py               石板、墙、木、瓦、雪的平铺贴图
python tools/ground_build.py              地面、山坡、松树
python tools/hall_build.py                山门殿、院墙、台阶
python tools/env_bake.py near1 16         烘光，还有 near2 32、far 20、terrain 20
python tools/env_pack.py                  场景打包
python tools/sky_build.py                 远山夜景
python tools/fx_build.py                  烟团、地裂
python tools/snd_build.py                 第一章的声音
```

配角在 `people_shape.py`，铜人在 `bronze_shape.py`，都用 `sdf.py` 里的 `Sculpt` 捏形。烘好的贴图有缓存（`build/bronze_bake.pkl`），只改骨骼和切块不用重烘。

第二章另有一套：

```
python tools/hall2_build.py               铜人堂的几何，然后 hall2_bake.py 48 烘光，hall2_pack.py 打包
python tools/tiles2_build.py              地砖和木墙的平铺贴图
python tools/atlas_build.py props2        木鱼、大鼓、灯架这些道具
python tools/bronze_build.py              铜人：造型在 bronze_shape.py，低模、骨骼、外壳切块、里头的人
python tools/snd2_build.py                第二章的声音，直接写进 web/snd/，名单在 list.json 的 c2
```

产物在 `build/`。贴图拷进 `web/assets/`，几何和声音包（`.bin` 加 `.json`）拷进 `build/raw/`，然后：

```
node tools/mesh.mjs         几何装成页面用的 json，顺带减面：手机版进 assets/s/，投影子用的粗模也在这里做（先 npm i meshoptimizer 到 npm/）
python tools/ship.py        声音拆成 mp3
python tools/tex.py         贴图转 AVIF，进 assets/x/；手机用的减半版进 assets/x/s/
python tools/half.py        旧浏览器用的减半 WebP
python tools/font_build.py  改过界面文字就重跑，否则新字没有字形
sh tools/stills.sh          开始界面用的三张剧照，从游戏里现摆现拍；造型或光影大改以后重拍
```

新做一个能打的角色，照 `statue_shape.py`（造型）→ `statue_build.py`（低模和切块）→ `statue.js`（招式）这条路走。

## 测试

先开 `python3 -m http.server 8123`。脚本从 `/opt/node-tools/node_modules/` 找 Playwright，换机器要改这个路径。

```
node test/flow.mjs 480 270 fl low skip                       真实点击走流程，最后一个参数换成 end 测收尾
node test/touch.mjs 844 390                                  真实触摸事件
node test/play.mjs 320 180 b "$(cat test/bots.txt)" test,nomenu,low    机器人打两场
node test/play.mjs 320 180 w "$(cat test/whole.txt)" test,nomenu,low   从开头打到结束页
node test/play.mjs 320 180 w2 "$(cat test/whole2.txt)" 'c2&test&nomenu'   第二章从头到尾
node test/front.mjs 844 390 1 low                            开始界面和设置，每一项是不是真的起作用；电脑用 1440 900 0
node test/moves.mjs 1、node test/moves.mjs 2                 机器人不常用的招，一样一样试
node test/lost.mjs                                           画面被显卡收走以后的恢复
node test/chapters.mjs                                       两章之间：菜单、接着打、断线、提前下载
node test/hall.mjs …                                         铜人堂定机位截图
node test/film.mjs …                                         动作逐帧拼图，用法见文件头
node test/mem.mjs 844 390 test,touch,nomenu 3                显存和每帧负担
node test/tune.mjs                                           十一种机器的画质调节模拟
node test/cost.mjs 844 390 test,low,nomenu,touch             每个网格画了多少三角形，影子和画面分开算
node test/size.mjs low                                       菜单出来前后各下载多少
node test/ab.mjs 844 390 test,low,nomenu,touch ph            和旧版同机位对比，旧版先解到 build/old/，再用 test/abshow.py 拼图
node test/old.mjs [c2] [low]                                老浏览器、断网、时断时续
node test/sounds.mjs、node test/mix.mjs                      音量和混音；mix.mjs 第 5 个参数写 2 是第二章
```

网址后面加 `#low` 强制低画质，加 `#fps` 显示帧率。`#test` 不自动跑循环，由脚本一步步推进。

## 更新网页

网址是 https://douqifeng.github.io/jinshen/ 。GitHub 的网页设置选 `main` 或 `gh-pages` 都能玩：`main` 根目录的 `index.html` 从 `web/` 里读文件，`gh-pages` 的内容就是 `web/`。改完提交以后：

```
sh tools/publish.sh
```

它给每个文件的地址加上内容指纹（`tools/stamp.py`），重做两个入口页，再把两个分支一起推上去。

## 约定

- 院子里大门在 −z，玩家从 +z 进来；单位是米。铜人堂也是从 +z 的门进，木鱼和铜镜在 −z 那头。
- 铜人的动作全挂在木鱼的拍子上（`fight2.js` 的 `onBeat`），第四拍是重的；音乐的鼓组也跟这个拍子走。
- 推开碎块的球（`phys.js` 的 `kinBall`）跟着人和金刚的手脚走。顿帧时一步只有千分之一秒，不能直接按位移算速度，否则碎块会被抽飞。
- 加一盏真灯会让所有材质重新编译，临时的光用 `W.over`。
- 主角没有武功，只有蛮力；整座寺都是兵器；打穿一座殿，殿就塌。
- 角上的红绳一直在。
- 剧情用背影、剪影和旁白演，不拍正脸。
