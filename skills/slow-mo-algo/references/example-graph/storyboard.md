# storyboard

## Elements
| id | type | slot | from | to | shows |
|---|---|---|---|---|---|
| prob | card | top | S1 | S17 | 题目卡片 |
| g | graph | main | S5 | S62 | 例子：5 个村子 A–E，7 条路 |
| routes | vars | side | S7 | S12 | 每条路线的米数 |
| grow | vars | side | S14 | S16 | 路线条数（程序数的） |
| dist | array | side | S18 | S61 | 从 A 出发目前知道的最近米数 |
| bad | vars | side | S41 | S45 | 按路最少走：几条路、米数、真正最近 |
| eq | formula | top | S46 | S52 | 更新的式子 |
| code | code | side | S53 | S61 | 代码 |
| term | term | main | S62 | S66 | 运行 |

## Looks
| meaning | op | elements | note |
|---|---|---|---|
| decided | green | g, dist | 定下来的村子：图上的点和 dist 的格子一起变绿 |
| unused | dim | bad | 不该拿来比的量 |

## Sentences
### S1
- say: 题目说，有 n 个村子，快递站在 1 号村子。
- means: 题目给了什么：村子的个数，快递站在哪
- eye: prob
- pink: none
- acts: show prob；white 卡片「有 n 个村子」「快递站在 1 号村子」
- hide: -
### S2
- say: 村子之间有 m 条路，来回都能走，每条路长 w 米。
- means: 路的条件：双向、有长度
- eye: prob
- pink: none
- acts: white 卡片「有 m 条路」「来回都能走」「每条路长 w 米」
- hide: -
### S3
- say: 要求快递站到每个村子最近是多少米，走不到的就输出 -1。
- means: 要求的是每个村子各自最近多少米，走不到输出 -1
- eye: prob
- pink: none
- acts: white 卡片「每个村子最近是多少米」「走不到的输出 -1」
- hide: -
### S4
- say: 路的长度最少是 1 米，后面讲为什么这个办法对，要用到这一点。
- means: 路长至少 1 是后面讲道理的关键条件
- eye: prob
- pink: prob[t:1 ≤ w ≤ 1000]
- acts: pink 卡片「1 ≤ w ≤ 1000」
- hide: -
### S5
- say: 拿这张小地图当例子，5 个村子，7 条路，快递站在 A。
- means: 例子：5 个村子、7 条路，从 A 出发
- eye: g
- pink: g[n:A]
- acts: show g；white 5 个点；white 7 条边；pink A
- hide: -
### S6
- say: 为了不和路的长度混在一起，村子用字母 A 到 E 来叫。
- means: 点用字母、边上是长度，两种数不会混
- eye: g
- pink: none
- acts: white 7 条边（长度）；count A 到 E（auto）
- hide: -
### S7
- say: 先看从 A 到 E 的一条路线，A、D、E，6 加 3 等于 9 米。
- means: 先算一条路线的长度
- eye: g
- pink: none
- acts: show routes；draw A-D-E；compute 6 + 3 进 routes 的 A-D-E
- hide: -
### S8
- say: 再看 A、B、D、E，4 加 1 加 3 等于 8 米，比 9 米近。
- means: 另一条路线，更近
- eye: g
- pink: none
- acts: draw A-B-D-E；compute 4 + 1 + 3；blink routes 的 A-D-E（9）
- hide: -
### S9
- say: 剩下的路线也一条一条算出来。
- means: 把剩下每一条都算出来（比较之前所有情况都要有）
- eye: routes
- pink: none
- acts: 三条路线各 draw + compute（compute 连着播）
- hide: -
### S10
- say: 从 A 到 E 一共 5 条路线，最近的是 A、C、B、D、E，7 米。
- means: 一共 5 条，比过全部以后最近的是 7 米那条
- eye: routes
- pink: routes[A-C-B-D-E]
- acts: count routes 的 5 项；pick 最小（pink A-C-B-D-E）；draw 这条路线
- hide: -
### S11
- say: 这条要走 4 条路，比 A、D、E 多走两条，却近了 2 米。
- means: 最近的路线路更多：路的条数和米数是两回事
- eye: g
- pink: none
- acts: count 这条路线的 4 条边；white routes 的 A-D-E；compute 9 - 7
- hide: -
### S12
- say: 题目要的是每个村子各自最近多少米，E 只是其中一个。
- means: 不只 E，每个村子都要
- eye: prob
- pink: none
- acts: white 卡片「每个村子最近是多少米」；blink E
- hide: -
### S13
- say: 最先想到的办法，是把每条路线挨个走完再挑，这叫深度优先搜索。
- means: 深度优先搜索这个直接做法：列出每条路线
- eye: g
- pink: none
- acts: hide routes；count 5 条路线（逐条画出，auto）
- hide: routes
### S14
- say: 可村子一多，路线的条数涨得非常快。
- means: 它不行：路线数涨得太快
- eye: grow
- pink: none
- acts: show grow
- hide: -
### S15
- say: 每两个村子之间都有路的话，8 个村子就有 1957 条路线。
- means: 程序数出来的：8 个村子 1957 条
- eye: grow
- pink: none
- acts: set grow 的 8 个村子 = 1957
- hide: -
### S16
- say: 10 个村子就有 109601 条，而题目里村子能多到 1000 个。
- means: 10 个村子 109601 条，而题目里能到 1000 个
- eye: grow
- pink: none
- acts: set grow 的 10 个村子；white 卡片「1 ≤ n ≤ 1000」
- hide: -
### S17
- say: 能不能不列路线，直接算出最短距离呢？
- means: 提出问题：不列路线，直接算距离
- eye: g
- pink: none
- acts: hide grow（不加别的动作，留给观众想）
- hide: grow
### S18
- say: 我们给每个村子配一个数，意思是目前知道的、从 A 到它最近多少米。
- means: 新办法：每个村子记一个目前知道的最近距离
- eye: dist
- pink: none
- acts: hide prob；show dist（空的 5 格）
- hide: prob
### S19
- say: 这一排数叫作 dist，第 1 格是 A，第 2 格是 B，按字母往后排。
- means: dist 的第几格对应哪个村子
- eye: dist
- pink: none
- acts: arrow dist 1 到 A、dist 2 到 B；其余 3 条 auto
- hide: -
### S20
- say: 一开始只知道 A 到自己是 0 米，别的村子先记成无穷大。
- means: 初值：A 是 0，其余还不知道
- eye: dist
- pink: none
- acts: set dist 1 = 0；set 2..5 = ∞（第一个以后 auto）
- hide: -
### S21
- say: 第一轮，在还没定下来的村子里挑 dist 最小的，是 A 的 0 米。
- means: 第一轮挑最小：A
- eye: dist
- pink: dist[1]
- acts: pick dist 1..5（auto）
- hide: -
### S22
- say: A 到自己就是 0 米，不可能更近了，把 A 定下来。
- means: A 已是最近，定下来
- eye: dist
- pink: none
- acts: blink dist 1；green A（图和 dist）
- hide: -
### S23
- say: 由 A 去 B 是 0 加 4 等于 4 米，比无穷大小，记下 4。
- means: 从 A 更新 B
- eye: g
- pink: none
- acts: relax A-B 进 dist 2
- hide: -
### S24
- say: 到 C 是 0 加 1 等于 1 米，记下 1。
- means: 从 A 更新 C
- eye: g
- pink: none
- acts: relax A-C 进 dist 3
- hide: -
### S25
- say: 到 D 是 0 加 6 等于 6 米，记下 6。
- means: 从 A 更新 D
- eye: g
- pink: none
- acts: relax A-D 进 dist 4
- hide: -
### S26
- say: 第二轮，在没定下来的 B、C、D、E 里挑最小的，是 C 的 1 米。
- means: 第二轮：在没定的 B、C、D、E 里挑最小，是 C
- eye: dist
- pink: dist[3]
- acts: pick dist 2..5（跳过已定的 A）
- hide: -
### S27
- say: C 能不能现在就定下来，要看别的路线里有没有比它近的。
- means: C 能不能定：要看别的路线会不会更近
- eye: g
- pink: g[n:C]
- acts: pink g 的 C；draw 别的路线的第一段 A-B、A-D
- hide: -
### S28
- say: 别的路线要么先走 4 米去 B，要么先走 6 米去 D，都比 1 米远了。
- means: 别的路线第一段就比 1 米长
- eye: g
- pink: g[n:C]
- acts: blink 边 A-B（4）、边 A-D（6）；blink dist 3（1）
- hide: -
### S29
- say: 路又至少 1 米长，再往后走只能更远，因此 A 到 C 最近就是 1 米。
- means: 路长为正，绕得越远越长，所以 C 的 1 米是最终的
- eye: g
- pink: g[n:C]
- acts: draw A-B-C（绕回来 6 米）；blink dist 3
- hide: -
### S30
- say: 把 C 定下来，再从 C 出发看它的邻居，A 已经定下来了，跳过它。
- means: 定下 C；接着看 C 的邻居，跳过已定的 A
- eye: g
- pink: none
- acts: green C（图和 dist）；white C 的三条边；blink A
- hide: -
### S31
- say: 去 B 是 1 加 2 等于 3 米，比记的 4 米近，把 B 改成 3。
- means: 经 C 到 B 更近，改
- eye: g
- pink: none
- acts: relax A-C-B 进 dist 2（3 < 4）
- hide: -
### S32
- say: 去 D 是 1 加 7 等于 8 米，比记的 6 米远，D 不改。
- means: 经 C 到 D 更远，不改
- eye: g
- pink: none
- acts: relax A-C-D（8 > 6，原来的 6 闪两下）
- hide: -
### S33
- say: 第三轮，在 B、D、E 里挑最小的，是 B 的 3 米，把 B 定下来。
- means: 第三轮：挑 B，定下
- eye: dist
- pink: dist[2]
- acts: pick dist 2、4、5；green B
- hide: -
### S34
- say: B 的邻居里，A 和 C 都定下来了，只用看 D。
- means: B 的邻居只有 D 没定
- eye: g
- pink: g[n:D]
- acts: white B 的三条边；blink A 和 C；pink D
- hide: -
### S35
- say: 去 D 是 3 加 1 等于 4 米，比 6 米近，D 改成 4。
- means: 经 B 到 D 更近，改成 4
- eye: g
- pink: none
- acts: relax A-C-B-D 进 dist 4
- hide: -
### S36
- say: 第四轮，在 D 和 E 里挑，D 的 4 米最小，把 D 定下来。
- means: 第四轮：挑 D，定下
- eye: dist
- pink: dist[4]
- acts: pick dist 4、5；green D
- hide: -
### S37
- say: D 的邻居里只有 E 还没定，去 E 是 4 加 3 等于 7 米。
- means: D 只剩邻居 E，经 D 到 E 是 7
- eye: g
- pink: none
- acts: white D-E；relax A-C-B-D-E 进 dist 5
- hide: -
### S38
- say: 第五轮只剩 E，把 E 定下来，它的邻居都已经定下来了。
- means: 第五轮：只剩 E，定下，没有要更新的
- eye: dist
- pink: dist[5]
- acts: pick dist 5；green E；blink D
- hide: -
### S39
- say: 5 个村子都定下来了，dist 里的 0、3、1、4、7 就是要求的结果。
- means: 全部定下，dist 即所求
- eye: dist
- pink: none
- acts: scan dist 1..5（auto）
- hide: -
### S40
- say: 到 E 是 7 米，和开头一条一条算的结果相同。
- means: 和题意段数出来的 7 米对上
- eye: dist
- pink: none
- acts: blink dist 5；draw A-C-B-D-E
- hide: -
### S41
- say: 有的朋友会想，路越少走得越近，先走路最少的那条就行。
- means: 常见的错误想法：路少就近
- eye: bad
- pink: none
- acts: show bad
- hide: -
### S42
- say: 照这个想法，A 到 E 会走 A、D、E，只要 2 条路。
- means: 照这个想法会走 A-D-E，2 条路
- eye: g
- pink: none
- acts: draw A-D-E；count 两条边进 bad 的几条路
- hide: -
### S43
- say: 可这条要 9 米，真正最近的是 7 米，多走了 2 米。
- means: 它算出 9 米，比真正的 7 米多 2
- eye: bad
- pink: none
- acts: compute 6 + 3 进米数；move dist 5 进最近；compute 9 - 7
- hide: -
### S44
- say: 错在把走了几条路当成了走了多少米，路少不一定近。
- means: 错在把条数当成米数
- eye: bad
- pink: none
- acts: white 几条路；white 米数；blink 最近
- hide: -
### S45
- say: 所以每一轮比的是 dist 里的米数，不是路的条数。
- means: 改法：每一轮比 dist 里的米数
- eye: dist
- pink: none
- acts: white dist 全部；dim bad 的几条路
- hide: -
### S46
- say: 把每一轮做的事写成一条式子。
- means: 写成式子
- eye: eq
- pink: none
- acts: hide bad；show eq（只有左边 dist[v] =）
- hide: bad
### S47
- say: u 是这一轮刚定下来的村子，v 是它还没定下来的邻居。
- means: u、v 是什么（拿第三轮当例子：u 是 B，v 是 D）
- eye: g
- pink: none
- acts: blink B；blink D
- hide: -
### S48
- say: w 是u 到 v 那条路有几米。
- means: w 是 u 到 v 的路长
- eye: g
- pink: none
- acts: white B-D
- hide: -
### S49
- say: dist[v] 等于原来的 dist[v] 和 dist[u] 加 w 里小的那个。
- means: 式子的右边：两者取小
- eye: eq
- pink: none
- acts: write eq 右边 min(dist[v], dist[u] + w)
- hide: -
### S50
- say: 前一项是 v 原来记的米数，后一项是先到 u 再走这条路。
- means: 两项各是什么
- eye: eq
- pink: eq[3]; eq[5]
- acts: pink 第一项；pink 第二项
- hide: -
### S51
- say: 这个办法叫 Dijkstra 算法，每一轮定下一个村子，直到走得到的都定下来。
- means: 起名字；每轮定一个，直到走得到的都定下
- eye: g
- pink: none
- acts: count 按定下的顺序 A、C、B、D、E
- hide: -
### S52
- say: 它能对，靠的是路长都不小于 1 米，挑出来的最小值不会再被绕得更近。
- means: 为什么对：路长为正，挑出的最小值不会被绕得更近
- eye: g
- pink: none
- acts: white 全部边；draw A-B-C
- hide: -
### S53
- say: 下面写代码，村子至多 1000 个，数组就开 1010 个。
- means: 开始写代码：数组大小
- eye: code
- pink: none
- acts: hide eq；place dist 到 main；show code；打出数组；亮第 5–7 行
- hide: eq
### S54
- say: g 存每两个村子间那条路的米数，0 表示没有路，因为路至少 1 米。
- means: g 存什么，0 为什么表示没有路
- eye: code
- pink: none
- acts: 亮第 5 行；white g 的全部边
- hide: -
### S55
- say: 读入每条路，来回都能走，g 里正反两格都存一份。
- means: 读路，正反都存
- eye: code
- pink: none
- acts: 打出第 11–17 行；亮第 15–16 行
- hide: -
### S56
- say: dist 全部先填上很大的数，当作还没算出，1 号村子 A 记成 0。
- means: dist 的初值
- eye: code
- pink: none
- acts: 打出第 18–21 行；white dist 1
- hide: -
### S57
- say: done 记每个村子定下来没有，1 表示定了，开始时全是 0。
- means: done 数组记定下来没有
- eye: code
- pink: none
- acts: 亮第 7 行；blink g 的 A（绿的就是定下来的）
- hide: -
### S58
- say: 每一轮先扫一遍，在没定下来、距离已知的村子里找最小的 u。
- means: 每一轮先找最小的 u
- eye: code
- pink: none
- acts: 打出第 22–30 行；亮第 23–30 行；左边 g、dist 留着对照
- hide: -
### S59
- say: 一个都找不到，剩下的村子就都走不到，提前结束。
- means: 找不到就结束
- eye: code
- pink: none
- acts: 打出第 31–33 行；g 上没有走不到的村子，不加动作
- hide: -
### S60
- say: 把 u 定下来，再用它更新每一个还没定下来的邻居 v。
- means: 定下 u，更新邻居
- eye: code
- pink: none
- acts: 打出第 34–39 行；亮第 36–37 行
- hide: -
### S61
- say: 最后依次输出 dist，还是很大的数就输出 -1。
- means: 输出
- eye: code
- pink: none
- acts: 打出第 41–48 行；亮第 42–43 行
- hide: -
### S62
- say: 拿这张小地图试一下，A 到 E 就是 1 到 5 号村子。
- means: 用例子测试；字母和编号的对应
- eye: term
- pink: none
- acts: hide code、dist；show term；print 输入（auto）；count A..E
- hide: dist, code
### S63
- say: 输出 0 3 1 4 7，和推导的结果相同。
- means: 输出和推导一致
- eye: term
- pink: none
- acts: hide g；print 输出
- hide: g
### S64
- say: 再试一组走不到的，3 个村子，只有 1 号和 2 号之间有路。
- means: 走不到的情况
- eye: term
- pink: none
- acts: print 输入两行
- hide: -
### S65
- say: 输出 0 5 -1，3 号村子走不到，所以是 -1。
- means: 走不到的输出 -1
- eye: term
- pink: none
- acts: print 输出
- hide: -
### S66
- say: 最后试只有 1 个村子的情况，输出 0。
- means: 最小的情况
- eye: term
- pink: none
- acts: print 输入；print 输出
- hide: -
