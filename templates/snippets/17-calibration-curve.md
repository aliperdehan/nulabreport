<!-- CALIBRATION CURVE (irspec 0.6.5). Run irspec session in the report folder.
     Keep the generated calibration_run.tex and its csv/calibration/ inputs
     beside report.md. The one-shot hook labels the generated [H] figure
     inside its float so the label survives rerunning the session. -->
The fit to the standards is shown in \cref{fig:session-calibration}.

```{=latex}
\AddToHookNext{env/figure/end}{\label{fig:session-calibration}}
\input{calibration_run.tex}
```
