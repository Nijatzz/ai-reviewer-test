# Background: the problem and lemmas that may be taken as proved

A central configuration of n equal masses in the plane is, after moving and scaling, a solution of F_i(x) = x_i - sum_(j != i) f(x_i - x_j) = 0 for i = 0, ..., n-1, with f(d) = d/|d|^3. The program has to find every solution up to rotation, reflection and relabelling. Summing all equations gives sum x_i = 0.

**Lemma 1a (all configurations).** After a rotation, a reflection and a relabelling: $x_0=(R,0)$ with $R=\max|x_i|$, the $x$-coordinates of bodies $1,\dots,n-1$ do not decrease, and $y_{n-1}\ge0$. The unknowns are $u=(R,x_1,y_1,\dots,x_{n-1},y_{n-1})$, so $m=2n-1$. The equation $F_{0,y}=0$ follows from the others.

**Lemma 2 (size).** (i) $R^2\ge (n-1)/(2n^{1/3})$. (ii) Let $z_1>\dots>z_n$ with $z_{n+1-i}=-z_i$, let $Z_k=z_1+\dots+z_k$, and suppose $Z_k>B_k(z):=\sum_{i\le k<j}(z_i-z_j)^{-2}$ for $1\le k<n$. Then $R<z_1$.

Notation for Lemma 3': g(x,s) = x/(x^2+s)^(3/2).

**Lemma 3' (range with a minimum distance).** On $\{x\in[x_0,x_1],\ y^2\in[s_0,s_1],\ x^2+y^2\ge m\}$ with $x_1\ge0$, put $q=\sqrt{\max(0,m-s_0)}$. If $x_1\le q$, then $x/r^3\le x_1m^{-3/2}$. Otherwise $x/r^3\le\max g(\cdot,s_0)$ over $[\max(x_0,0,q),x_1]$.

**Lemma 7 (exactly one solution near a point).** Let $c$ be a point, $\rho>0$, $J=DF(c)$ for the square system (without $F_{0,y}$ in case 1a), and $\bar r_{ij}=r_{ij}(c)-4\rho>0$. For an equation $r$ of body $i$ put $q_r=\sum_j100\rho^2/\bar r_{ij}^4$. Suppose some matrix $Y$ satisfies $|(YF(c))_v|+\sum_r|Y_{vr}|q_r+\rho\sum_k|(1-YJ)_{vk}|<\rho$ for every $v$. Then the cube $|u-c|_\infty\le\rho$ contains exactly one zero of $F$.

**Lemma 8 (minimum distance).** Let $z$ satisfy the hypotheses of Lemma 2(ii) and $P=Z_{\lfloor n/2\rfloor}$. Then $r_{ij}^2>1/P$ for every pair.

**Lemma 10 (coverage by strip labellings).** Cut $[-R_{\max},R_{\max}]$ into closed strips of $x$. Every configuration can be rotated, reflected and relabelled so that $x_0=(R,0)$ is a furthest body, the strips of the bodies $1,\dots,n-1$ do not decrease, bodies in the same strip are sorted by $y$, and $y_a+y_{n-1}\ge0$, where $a$ is the first body of the last strip in use. (So $y_{n-1}\ge0$, because $y_a\le y_{n-1}$.)

Notation for Lemmas 11 and 12: box with centre c and half-widths h, pair p = (i,j) with i > j, pi_p = c_i - c_j, D_p = rectangle that contains x_i - x_j, K_p = the points d of D_p with |d|^2 >= M. If some K_p is empty, the box holds no solution.

## Lemma 11 (saddle)

*Let $\alpha\ne0$. The Hessian of $\alpha\cdot f$ is indefinite at every $d\ne0$. So the maximum of $\varphi(d)=\alpha\cdot f(d)-\beta\cdot d$ over a compact $K\not\ni0$ lies on the boundary of $K$.*

## Lemma 12 (the test)

*Let $\lambda\in\mathbb R^{2n}$ and $\beta_p\in\mathbb R^2$ be arbitrary, $\alpha_p=\lambda_i-\lambda_j$, $u_p\ge\max_{K_p}(\alpha_p\cdot f-\beta_p\cdot d)+\beta_p\cdot\pi_p$, and $g_i=\lambda_i-\sum_{j\ne i}\pm\beta_{ij}$ (plus sign if $i>j$). If $\lambda\cdot c-\sum_pu_p-\sum_vh_v|g_v|>0$, the box contains no solution.*
