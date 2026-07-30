$ENV{'PATH'} = $ENV{'PATH'}.':/Users/peng/Library/Python/3.9/bin';
$ENV{'TEXINPUTS'} = '..//:';
$pdf_mode = 5;
$pdflatex = 'xelatex -shell-escape -synctex=1 -interaction=nonstopmode -file-line-error %O %S';
