---
title: "A report in parts --- demo"
author: "Student Name"
date: '\today'
experiment: 0
group: 0
---

<!-- Scaffold: front matter only. Everything else is in parts/, joined in
     filename order. `parts: auto` comes from the shared metadata.yaml, so
     nothing about the build is written here. Try, from this folder:

         pdfmd report                     the whole report (report.pdf)
         pdfmd report --list-parts        what is built, and in what order
         pdfmd report#discussion          one part (report.discussion.pdf)
         pdfmd report#discussion+appendix  several (a+b, in report order)

     A part built on its own still prints the full report's numbers for the
     parts it leaves out: pdfmd first runs LaTeX once over the whole report
     (`seed-labels: draft`, in metadata.yaml). `--seed-labels off` skips that
     pass: references into other parts then print as ??. -->

<!-- ============================================================
     BUILD NOTES
     
     Compiled with nulabreport v1.25.2, pdfmd v3.16.0 -- 2026-10-04 21:10:42

     Compile History:
       - Compiled with nulabreport v1.25.1, pdfmd v3.16.0 -- 2026-10-04 19:29:49
     ============================================================ -->
