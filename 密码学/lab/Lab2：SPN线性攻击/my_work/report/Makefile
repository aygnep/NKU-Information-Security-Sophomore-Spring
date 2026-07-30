MAIN = main
LATEX = xelatex
LATEXFLAGS = -shell-escape -interaction=nonstopmode

.PHONY: all clean rebuild

# 强制每次都编译
all:
	-$(LATEX) $(LATEXFLAGS) $(MAIN).tex
	-$(LATEX) $(LATEXFLAGS) $(MAIN).tex
	$(LATEX) $(LATEXFLAGS) $(MAIN).tex

rebuild: clean all

clean:
	rm -f *.aux *.log *.out *.toc *.fls *.fdb_latexmk *.synctex.gz
	rm -rf _minted

