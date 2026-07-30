TEX = xelatex
TARGET = spn_attack_report

all: $(TARGET).pdf

$(TARGET).pdf: $(TARGET).tex
	$(TEX) -synctex=1 -interaction=nonstopmode -file-line-error -shell-escape $(TARGET).tex
	$(TEX) -synctex=1 -interaction=nonstopmode -file-line-error -shell-escape $(TARGET).tex

clean:
	rm -f *.aux *.log *.out *.toc *.pdf *.synctex.gz
