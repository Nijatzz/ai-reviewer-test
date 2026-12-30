import java.math.*; import java.util.*;
/** Failing cases of the second round, run on the code of one version (exit code 1 = failing case found and printed).   WitnessHard halve|tiny|nodes|disc seconds [bodies]
 *  halve  the program halves a slanted box; what the next Newton step gets must cover the middle of the old box (exact arithmetic)
 *  tiny   cut of a box with a known solution, with multipliers of size 1e-25; the cut box must still hold the solution
 *  nodes  bound of a pair against the value of its function at the point where an edge of the rectangle crosses the circle r^2 = M
 *  disc   a point with x^2 + y^2 <= R^2 in a box where only the disc condition can cut; it must stay in the box */
public class WitnessHard extends Witness {
    public static void main(String[] a) {
        Cci.settings(); Cci.init(n = a.length > 2 ? Integer.parseInt(a[2]) : 5); N = 2 * n; P = Cci.P; m = Cci.M; r = new Random(5); long t0 = System.nanoTime(), tries = 0; double sec = Double.parseDouble(a[1]);
        ArrayList<double[]> sol = solutions(400); Cci.Tree T = new Cci.Tree();
        for (; (System.nanoTime() - t0) / 1e9 < sec; ) { double[] z = sol.get(r.nextInt(sol.size())); tries += switch (a[0]) { case "halve" -> halve(z); case "tiny" -> tiny(T.K, z); case "nodes" -> nodes(T.K); case "disc" -> disc(T.K); default -> throw new IllegalArgumentException(); }; }
        if (tries == 0) throw new IllegalStateException("nothing was tested"); System.out.println("holds  " + tries + " cases");
    }
    // ---- halve
    /** gives back 0 (little progress) for the first box, so that finish() halves it, and -1 for the halves */
    static class Rec extends Cci.Fin { final ArrayList<double[][]> seen = new ArrayList<>(); double[][] Q; @Override int step(double[] c, double[] T, double[][] Q, double[] bl, double[] bh) { this.Q = Q; seen.add(new double[][]{c.clone(), T.clone()}); return seen.size() == 1 ? 0 : -1; } }
    static final MathContext MC = new MathContext(50);
    /** exact solution t of Q t = b */
    static BigDecimal[] solve(double[][] Q, BigDecimal[] b) {
        int m = b.length; BigDecimal[][] A = new BigDecimal[m][m + 1]; for (int i = 0; i < m; i++) { for (int j = 0; j < m; j++) A[i][j] = new BigDecimal(Q[i][j]); A[i][m] = b[i]; }
        for (int k = 0; k < m; k++) { int p = k; for (int i = k; i < m; i++) if (A[i][k].abs().compareTo(A[p][k].abs()) > 0) p = i; BigDecimal[] t = A[k]; A[k] = A[p]; A[p] = t; for (int i = 0; i < m; i++) if (i != k) { BigDecimal f = A[i][k].divide(A[k][k], MC); for (int j = k; j <= m; j++) A[i][j] = A[i][j].subtract(f.multiply(A[k][j], MC), MC); } }
        BigDecimal[] x = new BigDecimal[m]; for (int k = 0; k < m; k++) x[k] = A[k][m].divide(A[k][k], MC); return x;
    }
    static int halve(double[] z) {
        double[] lo = new double[N], hi = new double[N]; double w = 0.01 * r.nextDouble(); for (int v = 0; v < N; v++) if (v != 1) { lo[v] = z[v] - w * U(0.5, 1); hi[v] = z[v] + w * U(0.5, 1); }
        Rec f = new Rec(); f.finish(lo, hi); if (f.seen.size() != 3) return 0; double[] c = f.seen.get(0)[0]; int m = N - 1, far = 0; double[] T0 = f.seen.get(0)[1]; for (int k = 0; k < m; k++) if (T0[k] > T0[far]) far = k; String s = "";
        for (int v = 0; v < N; v++) if (c[v] < lo[v] || c[v] > hi[v]) return 0;
        for (int h = 1; h < 3; h++) {
            double[] e = f.seen.get(h)[0], T = f.seen.get(h)[1]; BigDecimal[] b = new BigDecimal[m]; for (int j = 0; j < m; j++) b[j] = new BigDecimal(c[Cci.Fin.co(j)]).subtract(new BigDecimal(e[Cci.Fin.co(j)]));
            BigDecimal[] t = solve(f.Q, b); boolean in = true; for (int k = 0; k < m; k++) in &= t[k].abs().compareTo(new BigDecimal(T[k])) <= 0; if (in) return 1;
            s += (h == 1 ? "" : ", ") + "half " + h + " allows |t| <= " + T[far] + ", the point has |t| larger by " + t[far].abs().subtract(new BigDecimal(T[far])).doubleValue();
        }
        found("the middle of a slanted box (longest half-side " + T0[far] + ", direction " + far + ") lies in neither half: " + s); return 1;
    }
    // ---- tiny
    static int tiny(Cci.Kern K, double[] z) {
        int[] s = new int[n]; float[][] S = start(z, s); K.same = Cci.sameStrip(s); K.first = Cci.firstOfLast(s); for (int l = 0; l < L; l++) box(z, -2, 0, K.lo, K.hi, l);
        for (int v = 0; v < N; v++) for (int l = 0; l < L; l++) { K.lo[v * L + l] = Math.max(S[0][v], K.lo[v * L + l]); K.hi[v * L + l] = Math.min(S[1][v], K.hi[v * L + l]); }
        K.contract(); K.geometry(); for (int q = 0; q < K.lam.length; q++) K.lam[q] = (float) (1e-25 * r.nextGaussian()); for (int l = 0; l < L; l++) for (int p = 0; p < P; p++) { double[] q = slope(K, p, l); for (int e = 0; e < 2; e++) K.bet[(2 * p + e) * L + l] = (float) q[e]; }
        System.arraycopy(K.lo, 0, K.nlo, 0, K.lo.length); System.arraycopy(K.hi, 0, K.nhi, 0, K.hi.length); K.evaluate(); K.tighten();
        for (int l = 0; l < L; l++) for (int v = 0; v < N; v++) { int q = v * L + l; if (K.nlo[q] > z[v] + 1e-12 || K.nhi[q] < z[v] - 1e-12) found("solution coordinate " + v + " = " + z[v] + ", box [" + K.lo[q] + ", " + K.hi[q] + "], after the cut [" + K.nlo[q] + ", " + K.nhi[q] + "], S = " + K.Sv[l] + ", g = " + K.g[q]); }
        return L;
    }
    // ---- nodes
    static int nodes(Cci.Kern K) {
        boolean[] same = new boolean[n]; K.same = same; K.first = n - 1; for (int l = 0; l < L; l++) box(config(same), -2, 0.3, K.lo, K.hi, l); K.geometry(); int seen = 0;
        for (int q = 0; q < K.lam.length; q++) K.lam[q] = (float) r.nextGaussian(); for (int l = 0; l < L; l++) for (int p = 0; p < P; p++) { double[] q = slope(K, p, l); for (int e = 0; e < 2; e++) K.bet[(2 * p + e) * L + l] = (float) (q[e] * U(0.5, 1.5)); }
        K.evaluate();
        for (int p = 0; p < P; p++) if (K.arc[p]) for (int l = 0; l < L; l++) {
            int i = 2 * Cci.I[p], j = 2 * Cci.J[p]; double[] R = new double[4]; for (int e = 0; e < 2; e++) { R[2 * e] = (double) K.lo[(i + e) * L + l] - K.hi[(j + e) * L + l]; R[2 * e + 1] = (double) K.hi[(i + e) * L + l] - K.lo[(j + e) * L + l]; }
            double ax = (double) K.lam[i * L + l] - K.lam[j * L + l], ay = (double) K.lam[(i + 1) * L + l] - K.lam[(j + 1) * L + l], bx = K.bet[2 * p * L + l], by = K.bet[(2 * p + 1) * L + l], px = (double) K.c[i * L + l] - K.c[j * L + l], py = (double) K.c[(i + 1) * L + l] - K.c[(j + 1) * L + l];
            double[] g = {ax, ay, bx, by, bx * px + by * py - ax * K.ref[2 * p * L + l] - ay * K.ref[(2 * p + 1) * L + l]}; double bd = K.bound[p * L + l], slack = 0x1p-16 * (Math.abs(bd) + 10 * (Math.abs(ax) + Math.abs(ay) + Math.abs(bx) + Math.abs(by)));
            for (int e = 0; e < 4; e++) for (int d = -1; d < 2; d += 2) { double Y = R[e], u = m - Y * Y; if (u <= 0) continue; u = d * Math.sqrt(u) * (1 + 1e-14); double x = e < 2 ? Y : u, y = e < 2 ? u : Y; if (x < R[0] || x > R[1] || y < R[2] || y > R[3]) continue; seen++; double f = val(g, x, y);
                if (f > bd + slack) found("rectangle [" + R[0] + ", " + R[1] + "] x [" + R[2] + ", " + R[3] + "], alpha = (" + ax + ", " + ay + "), beta = (" + bx + ", " + by + "): value " + f + " at (" + x + ", " + y + "), where r^2 = M = " + m + ", but the bound is " + bd); }
        }
        return seen;
    }
    // ---- disc
    static int disc(Cci.Kern K) {
        K.same = new boolean[n]; K.first = n - 1; double[] x = new double[L], y = new double[L]; int b = 2 * (n - 1);
        for (int l = 0; l < L; l++) { for (int i = 0; i < n; i++) { K.lo[2 * i * L + l] = K.lo[(2 * i + 1) * L + l] = -Cci.Rhi; K.hi[2 * i * L + l] = K.hi[(2 * i + 1) * L + l] = Cci.Rhi; } K.lo[l] = Cci.Rlo; K.lo[L + l] = K.hi[L + l] = 0;
            float R = (float) U(Cci.Rlo * 1.05, Cci.Rhi), Y = R; for (int k = r.nextInt(6); k > 0; k--) Y = Math.nextDown(Y); K.hi[l] = R; K.lo[(b + 1) * L + l] = Y; y[l] = Y; x[l] = Math.sqrt(((double) R - Y) * ((double) R + Y)); }
        float[] R = K.hi.clone(); K.contract();
        for (int l = 0; l < L; l++) if (K.alive[l] == 0 || K.hi[b * L + l] < x[l] || K.lo[b * L + l] > -x[l]) found("R <= " + R[l] + ", y >= " + y[l] + ": the point (" + x[l] + ", " + y[l] + ") has x^2 + y^2 <= R^2, but the program " + (K.alive[l] == 0 ? "discards the box" : "allows only |x| <= " + K.hi[b * L + l]));
        return L;
    }
}
