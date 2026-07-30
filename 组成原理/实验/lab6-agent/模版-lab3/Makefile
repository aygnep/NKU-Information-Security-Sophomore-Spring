TEX = xelatex
TARGET = lab3
export PATH := $(PATH):/Users/peng/Library/Python/3.9/bin
export TEXINPUTS := ..//:

all: $(TARGET).pdf

$(TARGET).pdf: $(TARGET).tex
	$(TEX) -synctex=1 -interaction=nonstopmode -file-line-error -shell-escape $(TARGET).tex
	$(TEX) -synctex=1 -interaction=nonstopmode -file-line-error -shell-escape $(TARGET).tex
	$(TEX) -synctex=1 -interaction=nonstopmode -file-line-error -shell-escape $(TARGET).tex

clean:
	rm -f *.aux *.log *.out *.toc *.synctex.gz *.minted
