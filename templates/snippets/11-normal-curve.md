<!-- NORMAL CURVE OF A SET OF RESULTS, with the mean, the 95 % confidence interval
     and the individual results (qca; from CHEM220L LR2). Fill in, per panel:
       \mean, \sd   the mean and standard deviation of the RETAINED results
       \lo, \hi     the confidence-interval bounds (mean -/+ t*s/sqrt(n))
       xmin/xmax    the plotted range (about mean -/+ 4 sd)
       ymax         about 1.1 x the curve's peak, 1/(sd*sqrt(2*pi)), and the same in
                    the three \addplot lines that draw vertical bars
     Filled dots are retained results, a hollow dot an excluded one, drawn on the
     axis (y = 0, or a small height so it shows). Delete the dotted "disclosed
     value" line if there is none. Two panels use \hfill; for one, delete the
     second tikzpicture and set width=0.8\linewidth. Needs a {=latex} fence. -->
The 95\% confidence intervals are shown in \cref{fig:ci}.

```{=latex}
\begin{figure}[t]
\centering
% (a) first quantity
\def\mean{0.1148734}\def\sd{0.0021737}\def\lo{0.1094735}\def\hi{0.1202732}
\begin{tikzpicture}[baseline=(current axis.south),
  declare function={normal(\x)=exp(-(\x-\mean)^2/(2*\sd^2))/(\sd*sqrt(2*pi));}]
\begin{axis}[
  width=0.5\linewidth, height=5.2cm,
  title={(a)},
  xmin=0.1062, xmax=0.1236, ymin=0, ymax=200,
  xlabel={$C_{\ce{NaOH}}$ (\si{\molar})}, ylabel={Density},
  xtick={0.108,0.112,0.116,0.120}, ytick=\empty,
  scaled x ticks=false,
  x tick label style={/pgf/number format/.cd, fixed, fixed zerofill, precision=3},
  axis lines*=left, clip=false,
]
\addplot[draw=none, fill=blue!70!black, fill opacity=0.2, domain=\lo:\hi, samples=100] {normal(x)} \closedcycle;
\addplot[thick, blue!70!black, domain=0.1062:0.1236, samples=200] {normal(x)};
\addplot[thick, black] coordinates {(\mean,0) (\mean,200)};
\addplot[thick, dashed, red!80!black] coordinates {(\lo,0) (\lo,200)};
\addplot[thick, dashed, red!80!black] coordinates {(\hi,0) (\hi,200)};
\addplot[only marks, mark=*, mark size=1.8pt] coordinates {(0.1173641,0) (0.1133592,0) (0.1138968,0)};
\addplot[only marks, mark=o, mark size=1.8pt] coordinates {(0.1108477,12)};
\end{axis}
\end{tikzpicture}\hfill
% (b) second quantity
\def\mean{50.69111}\def\sd{1.222298}\def\lo{47.65475}\def\hi{53.72747}
\begin{tikzpicture}[baseline=(current axis.south),
  declare function={normal(\x)=exp(-(\x-\mean)^2/(2*\sd^2))/(\sd*sqrt(2*pi));}]
\begin{axis}[
  width=0.5\linewidth, height=5.2cm,
  title={(b)},
  xmin=45.8, xmax=55.6, ymin=0, ymax=0.36,
  xlabel={Mass \% KHP}, ylabel={Density}, ytick=\empty,
  xtick={46,48,50,52,54,56},
  axis lines*=left, clip=false,
]
\addplot[draw=none, fill=blue!70!black, fill opacity=0.2, domain=\lo:\hi, samples=100] {normal(x)} \closedcycle;
\addplot[thick, blue!70!black, domain=45.8:55.6, samples=200] {normal(x)};
\addplot[thick, black] coordinates {(\mean,0) (\mean,0.36)};
\addplot[thick, dashed, red!80!black] coordinates {(\lo,0) (\lo,0.36)};
\addplot[thick, dashed, red!80!black] coordinates {(\hi,0) (\hi,0.36)};
\addplot[thick, dotted, green!50!black] coordinates {(50,0) (50,0.36)};
\addplot[only marks, mark=*, mark size=1.8pt] coordinates {(49.29089,0) (51.23775,0) (51.54469,0)};
\addplot[only marks, mark=o, mark size=1.8pt] coordinates {(49.38830,0.022)};
\end{axis}
\end{tikzpicture}
\caption{Normal curves from the mean and standard deviation of the retained results for (a) the first quantity and (b) the second, with the mean (solid) and the 95\% confidence interval (shaded, dashed bounds). Filled markers are retained results, hollow markers excluded ones; the dotted line in (b) is the disclosed value.}\label{fig:ci}
\end{figure}
```
