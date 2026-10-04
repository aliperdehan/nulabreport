<!-- NUMBERED EQUATION AND REACTION. Equations are plain LaTeX in the markdown;
     give each a \label to refer back with \cref{...} (it writes "Equation 1" /
     "Reaction 1" by itself). The reaction environment numbers separately. -->
The retention factor is defined by \cref{eq:rf}.

\begin{equation}\label{eq:rf}
  R_f = \frac{d_{\text{spot}}}{d_{\text{front}}}
\end{equation}

The reduction is shown in \cref{rxn:main}.

```{=latex}
\begin{reaction}\label{rxn:main}
  \chemfig{R-CHO} ->[\ce{NaBH4}][\ce{CH3OH}] \chemfig{R-CH_2-OH}
\end{reaction}
```
