TEX = xelatex
TARGET = 平时作业2汇总
export PATH := $(PATH):/Users/peng/Library/Python/3.9/bin
export TEXINPUTS := .//:styles//:

all: $(TARGET).pdf

$(TARGET).pdf: $(TARGET).tex styles/yibin.sty
	$(TEX) -synctex=1 -interaction=nonstopmode -file-line-error -shell-escape $(TARGET).tex
	$(TEX) -synctex=1 -interaction=nonstopmode -file-line-error -shell-escape $(TARGET).tex

clean:
	rm -f *.aux *.log *.out *.toc *.pdf *.synctex.gz
