TEX = xelatex
TARGET = lab4实验报告
export PATH := $(PATH):/Users/peng/Library/Python/3.9/bin

all: $(TARGET).pdf

$(TARGET).pdf: $(TARGET).tex ../yibin.sty
	$(TEX) -synctex=1 -interaction=nonstopmode -file-line-error -shell-escape $(TARGET).tex
	$(TEX) -synctex=1 -interaction=nonstopmode -file-line-error -shell-escape $(TARGET).tex
	$(TEX) -synctex=1 -interaction=nonstopmode -file-line-error -shell-escape $(TARGET).tex
clean:
	rm -f *.aux *.log *.out *.toc *.synctex.gz 
	rm -f *.fls *.fdb_latexmk *.bbl *.blg
	rm -rf _minted-*
