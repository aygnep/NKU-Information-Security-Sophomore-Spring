TEX = report.tex
PDF = report.pdf
LATEX = xelatex
LATEXFLAGS = -interaction=nonstopmode -halt-on-error

.PHONY: all clean

all: $(TEX) img/summary.png
	$(LATEX) $(LATEXFLAGS) $(TEX)
	$(LATEX) $(LATEXFLAGS) $(TEX)

clean:
	rm -f *.aux *.log *.out *.toc *.lof *.lot *.bbl *.blg *.fls *.fdb_latexmk *.synctex.gz
