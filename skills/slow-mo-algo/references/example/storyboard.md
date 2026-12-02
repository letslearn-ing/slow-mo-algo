# storyboard

## Elements
| id | type | slot | from | to | shows |
|---|---|---|---|---|---|
| prob | card | top | S1 | S41 | 爬楼梯 |
| stairs | array | main | S3 | S32 | 4 级楼梯 |
| ways | list | main | S4 | S21 | 爬法（每次爬几级） |
| tally | vars | side | S4 | S21 |  |
| big | vars | side | S11 | S13 |  |
| f | array | main | S22 | S51 | f[i] |
| bad | code | side | S33 | S35 | 只写好 f[1] |
| badcalc | formula | side | S34 | S35 |  |
| eq | formula | main | S37 | S51 |  |
| code | code | side | S42 | S51 |  |
| term | term | main | S48 | S51 |  |

## Looks
| meaning | op | elements | note |
|---|---|---|---|
| aside | dim | ways | 这一类先放一边，不看 |

## Sentences
### S1
- say: 楼梯一共有 n 级，每次可以爬 1 级或者 2 级。
- means: 题目的两个条件：n 级，每次 1 或 2 级
- eye: prob
- pink: none
- acts: show prob；white prob 楼梯一共有 n 级 （楼梯一共有 n 级）；white prob 每次可以爬 1 级或者 2 级 （每次可以爬 1 级或者 2 级）
- hide: -
### S2
- say: 问爬到楼顶，一共有多少种不同的方法。
- means: 要求的是方法的种数
- eye: prob
- pink: none
- acts: white prob 爬到楼顶一共有多少种不同的方法 （一共有多少种不同的方法）
- hide: -
### S3
- say: 先拿一个小例子来想，假设楼梯只有 4 级。
- means: 换成一个小到能全部列出来的例子：4 级
- eye: stairs
- pink: none
- acts: show stairs
- hide: -
### S4
- say: 第一种爬法最好想，每次都爬 1 级，爬 4 次就到顶了。
- means: 第一种：全是 1 级
- eye: tally
- pink: none
- acts: show tally；show ways；append ways （每次都爬 1 级，爬 4 次就到顶了）；pointer stairs 1；append ways （每次都爬 1 级，爬 4 次就到顶了）；pointer stairs 2；append ways （每次都爬 1 级，爬 4 次就到顶了）；pointer stairs 3；append ways （每次都爬 1 级，爬 4 次就到顶了）；pointer stairs 4；pointer stairs （每次都爬 1 级，爬 4 次就到顶了）
- hide: -
### S5
- say: 也可以先爬两次 1 级，最后爬一次 2 级。
- means: 第二种：最后一步是 2 级
- eye: ways
- pink: none
- acts: append ways （先爬两次 1 级，最后爬一次 2 级）；pointer stairs 1；append ways （先爬两次 1 级，最后爬一次 2 级）；pointer stairs 2；append ways （先爬两次 1 级，最后爬一次 2 级）；pointer stairs 4；pointer stairs （先爬两次 1 级，最后爬一次 2 级）
- hide: -
### S6
- say: 把这个 2 挪到中间，就是 1、2、1。
- means: 2 挪到中间又是一种
- eye: ways
- pink: none
- acts: append ways （就是 1、2、1）；pointer stairs 1；append ways （就是 1、2、1）；pointer stairs 3；append ways （就是 1、2、1）；pointer stairs 4；pointer stairs （就是 1、2、1）
- hide: -
### S7
- say: 再挪到最前面，就是 2、1、1。
- means: 2 挪到最前面又是一种
- eye: ways
- pink: none
- acts: append ways （就是 2、1、1）；pointer stairs 2；append ways （就是 2、1、1）；pointer stairs 3；append ways （就是 2、1、1）；pointer stairs 4；pointer stairs （就是 2、1、1）
- hide: -
### S8
- say: 还可以两次都爬 2 级。
- means: 两步都是 2 级
- eye: ways
- pink: none
- acts: append ways （两次都爬 2 级）；pointer stairs 2；append ways （两次都爬 2 级）；pointer stairs 4；pointer stairs （两次都爬 2 级）
- hide: -
### S9
- say: 再也找不出别的了，所以 4 级楼梯一共有 5 种爬法。
- means: 列全了：一共 5 种（程序枚举核对过）
- eye: ways
- pink: none
- acts: count ways ["1", "2", "3", "4", "5"] var tally （一共有 5 种爬法）
- hide: -
### S10
- say: 最先想到的办法，是把每一种爬法都列出来再数，这叫深度优先搜索。
- means: 深度优先搜索这个直接做法：全部列出来再数
- eye: ways
- pink: none
- acts: -（不加动作）
- hide: -
- keep: stairs、tally（推导时还要在楼梯上看最后一步，tally 记两类各几种）
### S11
- say: 可是题目里的 n 最大是 45。
- means: 可是 n 能到 45
- eye: big
- pink: big[n]
- acts: show big；pink big n
- hide: -
- keep: stairs、tally（推导时还要在楼梯上看最后一步，tally 记两类各几种）
### S12
- say: 45 级楼梯的爬法有 1836311903 种，也就是 18 亿多种。
- means: 45 级的种数大到列不完（程序算的）
- eye: big
- pink: big[爬法]
- acts: pink big 爬法
- hide: -
- keep: stairs、tally（推导时还要在楼梯上看最后一步，tally 记两类各几种）
### S13
- say: 一种一种地列，要列 18 亿多次，太慢了。
- means: 所以一个个列太慢
- eye: big
- pink: big[爬法]
- acts: blink big 爬法
- hide: -
- keep: stairs、tally（推导时还要在楼梯上看最后一步，tally 记两类各几种）
### S14
- say: 那能不能不列出来，直接把种数算出来呢？
- means: 提出问题：不列，直接算
- eye: big
- pink: none
- acts: -（不加动作）
- hide: big
- keep: stairs、tally（推导时还要在楼梯上看最后一步，tally 记两类各几种）
### S15
- say: 这次不数整条爬法，只盯着每种爬法的最后一步。
- means: 换个角度：只看最后一步
- eye: ways
- pink: none
- acts: white ways [["1", 3], ["2", 2], ["3", 2], ["4", 2], ["5", 1]]
- hide: -
- keep: stairs、tally（推导时还要在楼梯上看最后一步，tally 记两类各几种）
### S16
- say: 最后一步要么爬 1 级，要么爬 2 级，只有这两种情况。
- means: 最后一步只能是两种之一
- eye: ways
- pink: none
- acts: blink ways [["1", 3], ["2", 2]]
- hide: -
- keep: stairs、tally（推导时还要在楼梯上看最后一步，tally 记两类各几种）
### S17
- say: 最后一步爬 1 级的有这 3 种。
- means: 最后一步是 1 级的有 3 种
- eye: ways
- pink: none
- acts: dim ways [["2", 0], ["2", 1], ["2", 2], ["5", 0], ["5", 1]] （最后一步爬 1 级的）；set tally 一共；count ways [["1", 3], ["3", 2], ["4", 2]] var tally （有这 3 种）
- hide: -
### S18
- say: 去掉最后这 1 级，前面正好是爬完 3 级的 3 种爬法。
- means: 去掉这一步，剩下的正好是 3 级的全部爬法（claim 检查过）
- eye: ways
- pink: none
- acts: dim ways [["1", 3], ["3", 2], ["4", 2]] （去掉最后这 1 级）；white stairs 3 （前面正好是爬完 3 级的 3 种爬法）；blink stairs 3 （前面正好是爬完 3 级的 3 种爬法）
- hide: -
### S19
- say: 最后一步爬 2 级的有 2 种，前面正好是爬完 2 级的 2 种爬法。
- means: 最后一步是 2 级的 2 种，对应 2 级的全部爬法
- eye: ways
- pink: none
- acts: dim ways [["1", 0], ["1", 1], ["1", 2], ["1", 3], ["3", 0], ["3", 1], ["3", 2], ["4", 0], ["4", 1], ["4", 2]] （最后一步爬 2 级的有 2 种）；count ways [["2", 2], ["5", 1]] var tally （最后一步爬 2 级的有 2 种）；white stairs 2 （前面正好是爬完 2 级的 2 种爬法）
- hide: -
### S20
- say: 3 加 2 等于 5，和我们一种一种数的结果相同。
- means: 两类加起来就是 4 级的答案，和数的结果相同
- eye: tally
- pink: none
- acts: compute 「{0} + {1}」 into tally 从 tally （3 加 2 等于 5）；blink tally 一共 （和我们一种一种数的结果相同）
- hide: -
### S21
- say: 这样一来，要算 4 级，只要知道 3 级和 2 级各有几种就行了。
- means: 所以 4 级只取决于 3 级和 2 级
- eye: stairs
- pink: none
- acts: white stairs [2, 3]
- hide: -
### S22
- say: 我们用一个数组 f 把每一级的种数记下来。
- means: 引入数组 f 记每一级
- eye: f
- pink: none
- acts: show f
- hide: ways, tally
### S23
- say: f[i] 表示爬到第 i 级一共有多少种方法。
- means: f[i] 的意思
- eye: f
- pink: none
- acts: arrow from stairs to f
- hide: -
### S24
- say: 下标从 1 开始，f[1] 就是第 1 级，和我们平时数楼梯一样。
- means: 下标从 1：第 1 格是第 1 级
- eye: f
- pink: f[1]
- acts: pink f 1 （f[1]）；arrow from stairs to f （就是第 1 级）
- hide: -
### S25
- say: 爬到第 1 级只有一种办法，就是爬 1 级，所以 f[1] 是 1。
- means: f[1] = 1 的理由
- eye: stairs
- pink: f[1]
- acts: pointer stairs 1 （就是爬 1 级）；set f 1 （f[1] 是 1）；pointer stairs （f[1] 是 1）
- hide: -
### S26
- say: 爬到第 2 级，可以爬两次 1 级，也可以一次爬 2 级。
- means: f[2] 的两种爬法
- eye: f
- pink: f[2]
- acts: pink f 2 （爬到第 2 级）；pointer stairs 1 （爬两次 1 级）；pointer stairs 2 （爬两次 1 级）；pointer stairs （一次爬 2 级）；pointer stairs 2 （一次爬 2 级）；pointer stairs （一次爬 2 级）
- hide: -
### S27
- say: 所以 f[2] 是 2。
- means: f[2] = 2
- eye: f
- pink: f[2]
- acts: set f 2
- hide: -
### S28
- say: 爬到第 3 级，最后一步是从第 2 级或者第 1 级上来的。
- means: 第 3 级是从第 2 级或第 1 级上来的
- eye: f
- pink: f[3]
- acts: pink f 3 （爬到第 3 级）；arrow from stairs to stairs （从第 2 级）；arrow from stairs to stairs （第 1 级上来的）
- hide: -
### S29
- say: 所以 f[3] 是 f[2] 与 f[1] 相加，2 加 1 等于 3。
- means: f[3] = f[2] + f[1] = 3
- eye: f
- pink: f[3]
- acts: fill f 「{0} + {1}」 3 从 f （2 加 1 等于 3）
- hide: -
### S30
- say: 到第 4 级也一样，要看第 3 级和第 2 级。
- means: 第 4 级同样看前两级
- eye: f
- pink: f[4]
- acts: pink f 4 （到第 4 级也一样）；arrow from stairs to stairs （第 3 级）；arrow from stairs to stairs （第 2 级）
- hide: -
### S31
- say: f[4] 等于 f[3] 加 f[2]，3 加 2 等于 5。
- means: f[4] = f[3] + f[2] = 5
- eye: f
- pink: f[4]
- acts: fill f 「{0} + {1}」 4 从 f （3 加 2 等于 5）
- hide: -
### S32
- say: 这个 5，和前面一种一种数的结果相同。
- means: 和开头数出来的 5 对上
- eye: f
- pink: f[4]
- acts: blink f 4
- hide: -
### S33
- say: 有的朋友会只写好 f[1]，从第 2 级开始就用加法来算。
- means: 常见错误：只写 f[1]，从 2 开始加
- eye: bad
- pink: none
- acts: show bad；打出代码 bad
- hide: stairs
- keep: f（规律和写代码时左边对照着看）
### S34
- say: 这样算 f[2] 时就要用到 f[0]，而 f[0] 是 0。
- means: 这样 f[2] 用到了 f[0]，而它是 0
- eye: badcalc
- pink: badcalc[4]
- acts: show badcalc （这样算 f[2] 时就要用到 f[0]）；pink badcalc 4 （f[0] 是 0）
- hide: -
- keep: f（规律和写代码时左边对照着看）
### S35
- say: 结果 f[2] 成了 1，少了一次爬 2 级的那种。
- means: f[2] 算成 1，漏了一种
- eye: badcalc
- pink: badcalc[8]
- acts: write badcalc （f[2] 成了 1）；pink badcalc 8 （f[2] 成了 1）
- hide: -
- keep: f（规律和写代码时左边对照着看）
### S36
- say: 所以前两级要先写好，加法从第 3 级开始。
- means: 改法：前两级先写好
- eye: badcalc
- pink: none
- acts: -（不加动作）
- hide: bad, badcalc
- keep: f（规律和写代码时左边对照着看）
### S37
- say: 我们把刚才的算法写成一般的式子。
- means: 把推导写成一般的式子
- eye: eq
- pink: none
- acts: show eq
- hide: -
- keep: f（规律和写代码时左边对照着看）
### S38
- say: f[i] 是爬到第 i 级的方法数。
- means: 左边 f[i] 的意思
- eye: eq
- pink: eq[0]
- acts: pink eq 0
- hide: -
- keep: f（规律和写代码时左边对照着看）
### S39
- say: 最后一步爬 1 级，是从第 i - 1 级上来的，有 f[i - 1] 种。
- means: 第一项：最后爬 1 级
- eye: eq
- pink: eq[2]
- acts: write eq （有 f[i - 1] 种）；pink eq 2 （有 f[i - 1] 种）
- hide: -
- keep: f（规律和写代码时左边对照着看）
### S40
- say: 最后一步爬 2 级，是从第 i - 2 级上来的，有 f[i - 2] 种。
- means: 第二项：最后爬 2 级
- eye: eq
- pink: eq[4]
- acts: write eq （有 f[i - 2] 种）；pink eq 4 （有 f[i - 2] 种）
- hide: -
- keep: f（规律和写代码时左边对照着看）
### S41
- say: 两种情况相加，得到 f[i]。
- means: 两项相加就是 f[i]
- eye: eq
- pink: none
- acts: blink eq 0
- hide: -
- keep: f（规律和写代码时左边对照着看）
### S42
- say: 下面来写代码。
- means: 开始写代码
- eye: code
- pink: none
- acts: show code；打出代码 code
- hide: prob
### S43
- say: 先开一个数组 f，n 最大是 45，开 50 个就够了。
- means: 数组大小的理由
- eye: code
- pink: none
- acts: 打出代码 code；亮行 code 4–5 行
- hide: -
### S44
- say: 然后读入 n。
- means: 读入
- eye: code
- pink: none
- acts: 打出代码 code；亮行 code 8–8 行
- hide: -
### S45
- say: 前两级先写好，f[1] 是 1，f[2] 是 2。
- means: 前两级的初值
- eye: code
- pink: none
- acts: 打出代码 code （前两级先写好）；亮行 code 9–10 行；white f [1, 2] （f[1] 是 1，f[2] 是 2）
- hide: -
### S46
- say: 从第 3 级开始，每一级都等于前两级加起来。
- means: 递推的循环
- eye: code
- pink: none
- acts: 打出代码 code （从第 3 级开始）；亮行 code 11–13 行；white eq [2, 4] （每一级都等于前两级加起来）
- hide: -
### S47
- say: 最后输出 f[n]，这就是方法数。
- means: 输出答案
- eye: code
- pink: none
- acts: 打出代码 code （最后输出 f[n]）；亮行 code 14–14 行；blink f 4 （这就是方法数）
- hide: -
### S48
- say: 我们用 4 级来试一试。
- means: 用 4 测试
- eye: code
- pink: none
- acts: 亮行 code；show term；print term
- hide: -
### S49
- say: 输出 5，和推导的结果相同。
- means: 输出和推导一致
- eye: term
- pink: none
- acts: print term
- hide: -
### S50
- say: 再试一个最大的，45 级。
- means: 用最大的 45 测试
- eye: term
- pink: none
- acts: print term
- hide: -
### S51
- say: 输出 1836311903，还在 int 装得下的范围里。
- means: 最大的结果 int 也装得下
- eye: term
- pink: none
- acts: print term
- hide: -
