![Course Graph · 课程知识图谱](assets/course-graph-overview.png)

# course-graph · 课程知识图谱

把教材和教学资源整理为有向知识图谱。适用于课程知识点提取、先修关系核查、微课挂接与离线浏览。

## 安装与试跑

Python 3.10+。把本仓库克隆到个人技能目录下的同名子目录，重新加载技能。也可以作为独立脚本使用：

    git clone https://github.com/hanhan761/course-graph.git
    cd course-graph
    python scripts/build.py examples/example.json demo

输出目录须为新路径。把 examples/arm.html 复制到 demo/，打开 demo/index.html，搜索“力臂”，检查前后关系和练习链接。

## 课堂使用

调用示例：用 $course-graph 根据我提供的材料讲清力矩和力臂，给出可复核的来源与验收步骤。

1. 确定课程边界与要解决的学习任务。按章节提取最小可教概念，保留教材版次、页码或课程资源编号。遇到同名概念先辨义，同义词归并。不得编造页码、课程数据或资源地址。
2. 仿照 examples/example.json 写 UTF-8 JSON。节点的 id 使用字母开头的英文标识，name、definition、source 必填；resource 可选，用 HTTPS 或相对输出页的资源路径。边写 from、to、relation、source。A 先修 B 表示先学 A 再学 B。组成、应用等用不同关系明确方向，不把相邻章节自动当成先修。自编关系注明待教师确认。
3. 在技能根目录运行 python scripts/build.py 输入.json 新输出目录。检查重复节点、悬空边、重复边、自环和先修环路。对孤立点逐个判断，缺少证据时保留孤立状态，不凑边。
4. 打开 index.html，搜索概念，分别沿入边与出边核查。相对资源需另行复制到对应目录。让同学从错题找概念、打开微课并回到自测；抽查手机与桌面。教师审核关系和定义后再交付。记录证据不足、断链、未验证的项目。
5. 交付 graph.json、离线关系浏览页、资源文件和核验记录。浏览器展示可导航的邻接关系，不依赖外部图库或网络服务。

## 许可

MIT。示例为自编教学材料。仓库不含课程私有资源或托管服务。
