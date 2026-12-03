---
title: "Smoke-test fixture: prelab mode"
author: "Student Name"
date: "01.09.2026"
---

Fixture document for `dependencies/smoke-test.sh`'s "v1.5+ features"
section -- exercises `prelab` mode, `\procstep`/`\proclist` (every key) and
`\prelabphysical`/`\prelabhazards`. Not meant to read as a real report.

```{=latex}
\prelabphysical{ethanol, khp, phenolphthalein}
  {Physical properties of the chemicals used}
\prelabhazards{ethanol, khp, phenolphthalein}
  {Flammability and hazards of the chemicals used}

\begin{proclist}
\procstep{Put on gloves and safety glasses before starting.}
\procstep[expected={a colourless solution}]
  {Dissolve the KHP sample in 50\,mL of distilled water.}
\procstep[noobs, notime]
  {Into a 125\,mL Erlenmeyer flask, weigh out the KHP sample.}
\procstep[obslabel={Colour change}, timelabel={Burette reading}]
  {Titrate with NaOH to the phenolphthalein endpoint.}
\procstep[photo, mass, yield, blank]
  {Recrystallise the crude product from hot ethanol.}
\procstep[extra={pH before}, extra={pH after}]
  {Record the pH before and after adding the buffer.}
\end{proclist}

\proccleanup{Rinse all glassware and return the burette to the stockroom.}
```
