import java.util.*;
import jdk.incubator.vector.FloatVector;
/** Runs the code of one version on known solutions and looks for a case that the proof excludes.   Witness split|force|cut|end seconds
 *  split  a box with a solution is divided by the program itself; the solution must lie in one of the two halves
 *  force  upper bound of x/r^3 on a rectangle against its value at one point of the rectangle
 *  cut    a box with a solution, multipliers of the program itself; the cut box must still hold the solution
 *  end    a slanted box with a solution; after one Newton step it must still hold it (any point x is a solution of F - F(x))
 *  exit code 1 = failing case found and printed, 0 = none found */
public class Witness extends Attack {
    static void found(String s) { System.out.println("FAILS  " + s); System.exit(1); }
    public static void main(String[] a) {
        Cci.settings(); Cci.init(n = 5); N = 2 * n; P = Cci.P; m = Cci.M; r = new Random(5); long t0 = System.nanoTime(), tries = 0; double sec = Double.parseDouble(a[1]);
        if (a[0].equals("force")) { force(0, 1, 0, 0, Math.nextUp(Math.sqrt(m)), 0); force(0, 2, 1, 1, Math.sqrt(0.5), 1); System.out.println("holds  both rectangles"); return; }
        ArrayList<double[]> sol = solutions(400); Cci.Tree T = new Cci.Tree(); Shifted E = new Shifted();
        for (; (System.nanoTime() - t0) / 1e9 < sec; tries++) { double[] z = sol.get(r.nextInt(sol.size())); if (a[0].equals("split")) split(T, z); else if (a[0].equals("cut")) cut(T.K, z); else end1(E); }
        System.out.println("holds  " + tries + " cases");
    }
    static void force(float x0, float x1, float s0, float s1, double x, double y) {
        float b = Cci.Kern.fhi(Cci.k(x0), Cci.k(x1), Cci.k(s0), Cci.k(s1)).lane(0); double r2 = x * x + y * y, v = x / (r2 * Math.sqrt(r2));
        if (v > b + (Math.abs(b) + 1) * 0x1p-18) found("x in [" + x0 + ", " + x1 + "], y^2 in [" + s0 + ", " + s1 + "]: x/r^3 = " + v + " at (" + x + ", " + y + "), r^2 = " + r2 + " >= M = " + m + ", but the bound is " + b);
    }
    static float[][] start(double[] z, int[] s) { for (int i = 1; i < n; i++) s[i] = (int) z[N + i]; float[] a = new float[N], b = new float[N]; Cci.startBox(s, a, b); return new float[][]{a, b}; }
    static void split(Cci.Tree T, double[] z) {
        int[] s = new int[n]; float[][] S = start(z, s); float[] lo = new float[N], hi = new float[N]; int w = r.nextInt(N); if (w == 1) return; double size = Math.pow(10, U(-1.2, -0.3));
        for (int v = 0; v < N; v++) { double q = v == w ? size : size * U(0.1, 1); lo[v] = v == 1 ? 0 : Math.max(S[0][v], down(z[v] - q * U(0.3, 1))); hi[v] = v == 1 ? 0 : Math.min(S[1][v], up(z[v] + q * U(0.3, 1))); }
        // choose the end hi[w] so that the program divides side w at the float just below the solution
        float f = down(z[w]); if (!(z[w] - f > 1e-10 && Math.nextUp(f) - z[w] > 1e-10)) return; float cut = Cci.CUT; double h = (f - (1 - (double) cut) * lo[w]) / cut; if (h > S[1][w]) return; hi[w] = (float) h;
        T.front = new ArrayList<>(); T.depth = 1; T.fin.sol.clear(); T.run(lo, hi, Cci.sameStrip(s), Cci.firstOfLast(s)); if (T.front.size() != 2) return;
        for (float[] c : T.front) { boolean in = true; for (int v = 0; v < N; v++) in &= c[v] <= z[v] + (v == w ? 0 : 1e-12) && z[v] <= c[N + v] + (v == w ? 0 : 1e-12); if (in) return; }
        found("solution coordinate " + w + " = " + z[w] + " lies in neither half: [" + T.front.get(0)[w] + ", " + T.front.get(0)[N + w] + "] and [" + T.front.get(1)[w] + ", " + T.front.get(1)[N + w] + "]");
    }
    static void cut(Cci.Kern K, double[] z) {
        int[] s = new int[n]; float[][] S = start(z, s); K.same = Cci.sameStrip(s); K.first = Cci.firstOfLast(s); for (int l = 0; l < L; l++) box(z, -3, 0.7, K.lo, K.hi, l);
        for (int v = 0; v < N; v++) for (int l = 0; l < L; l++) { K.lo[v * L + l] = Math.max(S[0][v], K.lo[v * L + l]); K.hi[v * L + l] = Math.min(S[1][v], K.hi[v * L + l]); }
        K.contract(); K.geometry(); for (float[] f : new float[][]{K.lam, K.bet, K.lamG, K.betG, K.slope, K.drop}) Arrays.fill(f, 0); Arrays.fill(K.newt, 1); System.arraycopy(K.lo, 0, K.nlo, 0, K.lo.length); System.arraycopy(K.hi, 0, K.nhi, 0, K.hi.length);
        for (int it = 0; it < 10; it++) {
            K.evaluate(); K.tighten();
            for (int l = 0; l < L; l++) for (int v = 0; v < N; v++) { int q = v * L + l; if (K.nlo[q] > z[v] + 1e-12 || K.nhi[q] < z[v] - 1e-12) found("solution coordinate " + v + " = " + z[v] + ", box [" + K.lo[q] + ", " + K.hi[q] + "], after the cut [" + K.nlo[q] + ", " + K.nhi[q] + "], proved S = " + K.Sv[l] + ", raw = " + K.raw[l]); }
            K.factor(); K.update();
        }
    }
    static void end1(Shifted f) {
        int m = f.m; double[] c = config(new boolean[n]), T = new double[m], x = c.clone(), lo = new double[N], hi = new double[N]; f.f0 = null; f.system(c); double[][] Q = Cci.Fin.one(m); Cci.Fin.orthogonal(Cci.Fin.copy(f.Je), Q); double s = Math.pow(10, U(-3, -1.2));
        int only = r.nextInt(m); for (int k = 0; k < m; k++) { T[k] = r.nextBoolean() || k == only ? s : s * 1e-3; double t = T[k] * (r.nextBoolean() ? 1 : -1) * (r.nextBoolean() ? 1 : r.nextDouble()); for (int j = 0; j < m; j++) x[Cci.Fin.co(j)] += Q[j][k] * t; } if (!feasible(x, new boolean[n])) return;
        for (int v = 0; v < N; v++) { lo[v] = x[v] - 1; hi[v] = x[v] + 1; if (v == 1) lo[v] = hi[v] = 0; } f.system(x); f.f0 = f.F.clone();
        double[] c0 = c.clone(), T0 = T.clone(); int z = f.step(c, T, Q, lo, hi); double o = z < 0 ? 1 : out(c, T, Q, x);
        if (o > 1e-11) found("the solution is " + (z < 0 ? "discarded" : o + " outside of the new box (new half-widths " + Arrays.toString(T) + ")") + "; old slanted box around " + Arrays.toString(c0) + ", half-widths " + Arrays.toString(T0));
    }
}
