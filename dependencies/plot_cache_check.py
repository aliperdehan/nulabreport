#!/usr/bin/env python3
"""Plot-cache check (nulabreport >= 1.26.0, pdfmd >= 3.18.0; the scheme cases pdfmd >= 3.28.34), run by smoke-test.sh.

In a throwaway report folder (the snippets' one: IR spectra, a stack, an
overlay, a chromatogram, a titration curve), with its OWN cache folder:
  1. build without any cache                       -> reference
  2. build with --cache-plots (nothing cached yet) -> must store plots
  3. build again                                   -> must find them (store none)
  4. words of (3) must sit where the reference's do (the finished text and the
     tick labels of every plot, to 0.05 bp; the odd one at a rounding boundary
     is fine)
  5. change one of the CSVs a plot reads, build with the cache, and build
     without it: the two must agree, and must differ from the unedited
     reference -- a stale plot would fail one or the other.
  6. the same for chemfig schemes (v1.28.5): plain ones, one with named atoms and its \\chemmove arrow (one picture,
     typeset twice by pdfmd), and the two that stay inline (a ~, a colour); a change to a
     \\setchemfig value before a scheme must show in the cached build as it does in the uncached one.
  7. the reference build is the snippets' report: every snippet builds, no reference is left undefined.
The uncached builds run side by side with the cached chain (v1.28.10).
Exit status 0 only if all of that holds."""
import collections, os, re, shutil, subprocess, sys
from pathlib import Path

report = Path(sys.argv[1])
pdfmd = sys.argv[2:]
env = dict(os.environ, XDG_CACHE_HOME=str(report.parent / "xdg-cache"))
if os.name == "nt":   # pdfmd keeps its cache in %LOCALAPPDATA%\pdfmd there and ignores XDG_CACHE_HOME
    env["LOCALAPPDATA"] = env["XDG_CACHE_HOME"]
shutil.rmtree(env["XDG_CACHE_HOME"], ignore_errors=True)

def build(*flags, where=None):
    where = where or report
    r = subprocess.run([*pdfmd, "report", *flags], cwd=where, env=env, capture_output=True, text=True)
    if r.returncode or not (where / "report.pdf").exists():
        print("BUILD FAILED:", flags, where.name, "\n", (r.stdout + r.stderr)[-800:]); sys.exit(1)
    return r.stdout

def words(pdf):
    out = subprocess.run(["pdftotext", "-enc", "UTF-8", "-eol", "unix", "-bbox", str(pdf), "-"], capture_output=True, text=True, encoding="utf-8").stdout
    items = collections.defaultdict(list)
    for pi, page in enumerate(out.split("<page ")[1:]):
        for m in re.finditer(r'xMin="([\d.]+)" yMin="([\d.]+)"[^>]*>([^<]*)<', page):
            items[(pi, m.group(3))].append((float(m.group(1)), float(m.group(2))))
    return {k: sorted(v) for k, v in items.items()}

def raster_max(pdf_a, pdf_b, tag):
    """Largest difference between the two PDFs' pages, 2 px blurred at 80 dpi:
    anti-aliasing noise is below ~60, a wrong colour or a missing line is 150+.
    None if Pillow is not installed."""
    try:
        from PIL import Image, ImageChops, ImageFilter
    except ImportError:
        return None
    worst = 0
    for name, pdf in (("a", pdf_a), ("b", pdf_b)):
        subprocess.run(["pdftoppm", "-r", "80", "-png", str(pdf), str(report / f"rast-{tag}-{name}")], check=True)
    for fa in sorted(report.glob(f"rast-{tag}-a-*.png")):
        fb = fa.with_name(fa.name.replace(f"{tag}-a-", f"{tag}-b-"))
        a = Image.open(fa).convert("RGB").filter(ImageFilter.GaussianBlur(2))
        b = Image.open(fb).convert("RGB").filter(ImageFilter.GaussianBlur(2))
        diff = ImageChops.difference(a, b)
        pixels = getattr(diff, "get_flattened_data", diff.getdata)()
        worst = max(worst, max(max(p) for p in pixels))
        fa.unlink(); fb.unlink()
    return worst

def keep(name, where=None):
    where = where or report
    shutil.copy(where / "report.pdf", report / f"{name}.pdf"); return report / f"{name}.pdf"

def same(a, b, what, tol=0.05):
    """Every word of one PDF is in the other, on the same page, within tol bp."""
    bad = 0
    for key in set(a) | set(b):
        pa, pb = a.get(key, []), b.get(key, [])
        if len(pa) != len(pb):
            bad += abs(len(pa) - len(pb)); continue
        bad += sum(1 for (x1, y1), (x2, y2) in zip(pa, pb) if abs(x1 - x2) > tol or abs(y1 - y2) > tol)
    total = max(1, sum(len(v) for v in a.values()))
    ok = bad == 0
    print(f"  {'ok  ' if ok else 'FAIL'} {what}: {bad} of {total} words differ by more than {tol} bp")
    return ok

# Two plots whose written arguments are identical but whose colours come from
# keys the package consumes before it draws (trace color / overlay colors): a
# cache that keyed on the arguments alone would give both the same picture.
(report / "parts" / "975-hidden-state.md").write_text(
    "# Hidden state\n\n```{=latex}\n"
    "\\irspectrum[trace color=blue,ymin=40]{ir/plain/product_plain.csv}{Transmittance \\%}{3279.4/75.47}{Blue trace.}\n"
    "\\irspectrum[ymin=40]{ir/plain/product_plain.csv}{Transmittance \\%}{3279.4/75.47}{Default trace.}\n"
    "\\irspectrumoverlay[overlay colors={blue,green}]{\\irpanel{ir/plain/product_plain.csv}{}{3279.4/75.47}\n"
    " \\irpanel{ir/plain/reagent_plain.csv}{}{3320.8/62}}{Overlay, blue and green.}\n"
    "\\irspectrumoverlay{\\irpanel{ir/plain/product_plain.csv}{}{3279.4/75.47}\n"
    " \\irpanel{ir/plain/reagent_plain.csv}{}{3320.8/62}}{Overlay, default colours.}\n"
    '{\\irspectrum[][none]{ir/plain/product_plain.csv}{Transmittance \\%}{}{}}\n'
    '{\\sffamily \\irspectrum[][none]{ir/plain/product_plain.csv}{Transmittance \\%}{}{}}\n'
    '{\\bfseries \\irspectrum[][none]{ir/plain/product_plain.csv}{Transmittance \\%}{}{}}\n'
    '{\\itshape \\irspectrum[][none]{ir/plain/product_plain.csv}{Transmittance \\%}{}{}}\n'
    "```\n")

def schemes(sep):
    return (
        "# Schemes\n\n```{=latex}\n"
        "\\begin{center}\n\\begingroup\\setchemfig{atom sep=%sem,compound sep=2.4em}\\small\n"
        "\\schemestart \\chemfig{*6(-=-=-=)} \\arrow{->}[,1.2] \\chemfig{*6(-=-=-(-OH)=)} \\schemestop\n"
        "\\endgroup\n\\end{center}\n\n"
        "\\begin{center}\n\\begingroup\\setchemfig{atom sep=%sem}\n"
        "\\schemestart \\chemfig{*6(-=@{a1}-=-=)} \\+ \\chemfig{@{b1}O=O} \\arrow{->} \\chemfig{*6(-=-=-(-O-)=)} \\schemestop\n"
        "\\chemmove{\\draw[->] (a1) to[bend left=30] (b1);}\n\\endgroup\n\\end{center}\n\n"
        "\\begin{center}\\schemestart \\chemfig{C~C-C} \\schemestop\\end{center}\n\n"
        "\\begin{center}{\\color{red}\\schemestart \\chemfig{*5(-=-=-)} \\schemestop}\\end{center}\n"
        "```\n") % (sep, sep)

(report / "parts" / "976-schemes.md").write_text(schemes("1.9"))

ok = True
# The uncached builds (the reference, and the same after each edit) depend on nothing the cache holds, so they run
# side by side with the chain of cached builds, each in its own copy of the folder (v1.28.10: about 40 % less wall
# time). The cached builds stay in `report`, in their original order: cold, warm, CSV edit, scheme edit.
from concurrent.futures import ThreadPoolExecutor

csv = next(report.glob("ir/plain/product_plain.csv"))
original = csv.read_text()
lines = original.splitlines()
edited = "\n".join([lines[0]] + [f"{l.split(',')[0]},{float(l.split(',')[1]) * 0.8:.4f}" for l in lines[1:]]) + "\n"

def copy_of(tag, csv_text=None, scheme_sep=None):
    d = report.parent / f"{report.name}-{tag}"
    shutil.rmtree(d, ignore_errors=True)
    shutil.copytree(report, d, symlinks=True)
    if csv_text is not None:
        (d / "ir/plain/product_plain.csv").write_text(csv_text)
    if scheme_sep is not None:
        (d / "parts" / "976-schemes.md").write_text(schemes(scheme_sep))
    return d

def plain(tag, d):
    build("--no-cache", where=d)
    return words(keep(tag, d))

copies = [copy_of("ref"), copy_of("edit", edited), copy_of("scheme", edited, "2.6")]
pool = ThreadPoolExecutor(max_workers=3)
jobs = [pool.submit(plain, tag, d) for tag, d in zip(("ref", "edited-plain", "scheme-plain"), copies)]
try:
    cold = build("--cache-plots");          keep("cold")
    if "PLOTS  stored" not in cold:
        print("  FAIL the first --cache-plots build stored no plots"); ok = False
    else:
        print("  ok   the first build stored plots:", re.search(r"stored (\d+)", cold).group(1))
    warm = build("--cache-plots");          warmw = words(keep("warm"))
    if "PLOTS  stored" in warm:
        print("  FAIL the second build still had plots to store"); ok = False
    else:
        print("  ok   the second build found every plot")
    ref = jobs[0].result()
    # the reference build is the snippets' report: it must build with no reference left undefined
    undefined = subprocess.run(["pdftotext", "-enc", "UTF-8", "-eol", "unix", str(report / "ref.pdf"), "-"],
                               capture_output=True, text=True, encoding="utf-8").stdout.count("??")
    print(f"  {'ok  ' if not undefined else 'FAIL'} every snippet builds" + ("" if not undefined else f" ({undefined} undefined references)"))
    ok &= not undefined
    ok &= same(ref, warmw, "cached build vs uncached")
    r = raster_max(report / "ref.pdf", report / "warm.pdf", "w")
    if r is None:
        print("  skip the picture comparison (Pillow is not installed)")
    else:
        good = r < 90
        print(f"  {'ok  ' if good else 'FAIL'} cached vs uncached pages as pictures: largest blurred difference {r}/255")
        ok &= good

    csv.write_text(edited)
    build("--cache-plots");                 ec = words(keep("edited-cached"))
    eu = jobs[1].result()
    ok &= same(ec, eu, "after a CSV edit: cached vs uncached")
    r = raster_max(report / "edited-cached.pdf", report / "edited-plain.pdf", "e")
    if r is not None:
        good = r < 90
        print(f"  {'ok  ' if good else 'FAIL'} after the edit, as pictures: largest blurred difference {r}/255")
        ok &= good
    moved = sum(1 for k in set(ec) | set(ref) if ec.get(k) != ref.get(k))
    if moved < 5:
        print("  FAIL the edit changed almost nothing on the page; the check proves nothing"); ok = False
    else:
        print(f"  ok   the edit is visible ({moved} distinct words changed or moved)")
    # a chemfig setting set before a scheme is part of what the cached picture shows
    (report / "parts" / "976-schemes.md").write_text(schemes("2.6"))
    build("--cache-plots");                  sc = words(keep("scheme-cached"))
    su = jobs[2].result()
    ok &= same(sc, su, "after a \\setchemfig edit: cached vs uncached")
    r = raster_max(report / "scheme-cached.pdf", report / "scheme-plain.pdf", "s")
    if r is not None:
        good = r < 90
        print(f"  {'ok  ' if good else 'FAIL'} after the scheme edit, as pictures: largest blurred difference {r}/255")
        ok &= good
finally:
    pool.shutdown(wait=True)
    csv.write_text(original)
    (report / "parts" / "975-hidden-state.md").unlink(missing_ok=True)
    (report / "parts" / "976-schemes.md").unlink(missing_ok=True)
    for d in copies:
        shutil.rmtree(d, ignore_errors=True)
sys.exit(0 if ok else 1)
