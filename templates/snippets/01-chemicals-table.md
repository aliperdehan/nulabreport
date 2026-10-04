<!-- CHEMICALS TABLE (all courses). Paste into the Chemicals part.
     Replace the keys with the compounds you used; a key must exist in
     chemicals.tex (add missing ones THERE, never inline). `key[0.11487~M]` puts
     a concentration under the name. The call has several arguments, so it MUST
     sit in a {=latex} fence: bare in markdown, pandoc truncates it. -->
Physical and hazard data for the chemicals used are summarised in \cref{tbl:chemicals} [@pubchem].

```{=latex}
\chemicals{acetanilide, water, sodium-hydroxide[0.11487~M]}
  {\label{tbl:chemicals}Properties of the chemicals used}
```
