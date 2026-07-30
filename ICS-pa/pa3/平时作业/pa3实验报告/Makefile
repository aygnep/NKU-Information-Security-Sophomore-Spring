TEX = xelatex
MAIN_TARGET = PA3实验报告
HW_TARGET = 平时作业3汇总
export PATH := $(PATH):/Users/peng/Library/Python/3.9/bin
export TEXINPUTS := .//:styles//:

all: $(MAIN_TARGET).pdf $(HW_TARGET).pdf

$(MAIN_TARGET).pdf: $(MAIN_TARGET).tex styles/yibin.sty
	$(TEX) -synctex=1 -interaction=nonstopmode -file-line-error -shell-escape $(MAIN_TARGET).tex
	$(TEX) -synctex=1 -interaction=nonstopmode -file-line-error -shell-escape $(MAIN_TARGET).tex

$(HW_TARGET).pdf: $(HW_TARGET).tex styles/yibin.sty
	$(TEX) -synctex=1 -interaction=nonstopmode -file-line-error -shell-escape $(HW_TARGET).tex
	$(TEX) -synctex=1 -interaction=nonstopmode -file-line-error -shell-escape $(HW_TARGET).tex

clean:
	rm -f *.aux *.log *.out *.toc *.pdf *.synctex.gz
