<!-- A STRUCTURE (or small table) BESIDE THE TEXT THAT DISCUSSES IT (qca; the
     CHEM220L LR2 pattern). The environment must come BEFORE the paragraph that
     should wrap around it: {r} puts it on the right, {auto} sizes it to its
     content. sidetable works the same for a small table. Needs a {=latex}
     fence. -->
```{=latex}
\begin{sidefigure}{r}{auto}
\chemfig{**6(---(-(=[3]O)-[-1]O^{-}K^{+})-(-(=[5]O)-[1]OH)--)}
\caption{Potassium hydrogen phthalate.\label{fig:khp}}
\end{sidefigure}
```
Potassium hydrogen phthalate (KHP, \cref{fig:khp}) is a monoprotic acid with respect
to the titration in this experiment, despite carrying two carboxyl-derived groups ---
only one is still protonated. Text written straight after the figure flows around it,
which is why the figure comes first, not after the paragraph.
