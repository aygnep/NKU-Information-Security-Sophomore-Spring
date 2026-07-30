import os
import sys
import re
import glob

def md_to_tex(md_text, lab_name):
    # Base preamble
    tex = [
        "\\documentclass[a4paper]{article}",
        "\\usepackage{yibin}",
        "",
        "\\begin{document}",
        "",
        "\\renewcommand{\\contentsname}{目\\ 录}",
        "\\renewcommand{\\appendixname}{附录}",
        "\\newcommand{\\appendixpagename}{附录}",
        "\\renewcommand{\\refname}{参考文献}",
        "\\renewcommand{\\figurename}{图}",
        "\\renewcommand{\\tablename}{表}",
        "\\renewcommand{\\today}{\\number\\year 年 \\number\\month 月 \\number\\day 日}",
        "",
        "% 封面",
        "\\title{{\\Huge 《软件安全》实验报告{\\large\\linebreak\\\\}}{\\Large 实验名称：" + lab_name + "\\linebreak\\linebreak}}",
        "\\author{\\\\",
        "姓\\ 名: \\underline{\\hspace{3cm}}\\\\",
        "学\\ 号: \\underline{\\hspace{3cm}}\\\\",
        "班\\ 级: \\underline{\\hspace{3cm}}\\\\\\\\",
        "软件安全实验\\\\",
        "}",
        "\\date{\\today}",
        "\\maketitle",
        "\\newpage",
        "",
        "\\begin{center}",
        "\\tableofcontents\\label{c}",
        "\\end{center}",
        "\\newpage",
        ""
    ]

    lines = md_text.split('\n')
    
    in_code = False
    in_table = False
    code_lang = ""
    table_lines = []

    i = 0
    while i < len(lines):
        line = lines[i].strip()
        
        # Code blocks
        if line.startswith("```"):
            if not in_code:
                in_code = True
                code_lang = line[3:].strip()
                if not code_lang: code_lang = "text"
                if code_lang.lower() == "assembly" or code_lang.lower() == "asm": code_lang = "nasm"
                tex.append(f"\\begin{{maccode}}[代码]{{{code_lang}}}")
            else:
                in_code = False
                tex.append("\\end{maccode}")
            i += 1
            continue

        if in_code:
            tex.append(lines[i]) # keep indentation
            i += 1
            continue

        # Skip original headers containing cover page details
        if "<center>" in line or "姓名：" in line or "《软件安全》实验报告" in line:
            i += 1
            continue
            
        # Tables
        if line.startswith("|") and line.endswith("|"):
            if not in_table:
                in_table = True
                table_lines = []
            table_lines.append(line)
            i += 1
            continue
        elif in_table:
            # Render table
            in_table = False
            tex.append("\\begin{table}[H]")
            tex.append("    \\centering")
            aligns = []
            for col in table_lines[0].split("|")[1:-1]:
                aligns.append("l")
            tex.append("    \\begin{tabular}{" + "".join(aligns) + "}")
            tex.append("    \\toprule")
            
            for t_idx, t_line in enumerate(table_lines):
                if "---" in t_line:
                    tex.append("    \\midrule")
                    continue
                cols = [c.strip() for c in t_line.split("|")[1:-1]]
                tex_row = " & ".join(cols) + " \\\\"
                tex.append("    " + tex_row)
            
            tex.append("    \\bottomrule")
            tex.append("    \\end{tabular}")
            tex.append("\\end{table}")
            
        # Headings
        if line.startswith("### "):
            tex.append(f"\\subsubsection{{{line[4:].strip()}}}")
            i += 1
            continue
        if line.startswith("## "):
            tex.append(f"\\subsection{{{line[3:].strip()}}}")
            i += 1
            continue
        if line.startswith("# "):
            if "实验名称" in line: # Skip redundant lab name header
                i += 1
                continue
            tex.append(f"\\section{{{line[2:].strip()}}}")
            i += 1
            continue
            
        # Bold
        line = re.sub(r'\*\*(.*?)\*\*', r'\\textbf{\1}', line)
        # Inline code
        line = re.sub(r'`(.*?)`', r'\\texttt{\1}', line)
        # Images (just display as bold placeholer if missing, or use actual latex if we have path)
        line = re.sub(r'!\[(.*?)\]\((.*?)\)', r'\\textbf{【图片图示：\1】}', line)
        
        # Specific cleaning
        if line == "---" or "***" in line:
            i+=1
            continue

        tex.append(line)
        i += 1

    tex.append("\n\\end{document}")
    
    return "\n".join(tex)

def main():
    md_files = glob.glob("*.md")
    for md_file in md_files:
        if "对话历史" in md_file: continue
        
        # Parse lab name (e.g. lab10)
        lab_id = re.search(r'lab\d+', md_file, re.IGNORECASE)
        if not lab_id: continue
        lab_name = lab_id.group(0).lower()
        
        if lab_name == "lab4": continue # already done manually
        
        print(f"Processing {md_file} -> {lab_name}")
        
        with open(md_file, "r", encoding="utf-8") as f:
            md_text = f.read()
            
        tex_text = md_to_tex(md_text, lab_name.upper())
        
        # Create directory
        if not os.path.exists(lab_name):
            os.makedirs(lab_name)
        if not os.path.exists(os.path.join(lab_name, "images")):
            os.makedirs(os.path.join(lab_name, "images"))
            
        tex_path = os.path.join(lab_name, f"{lab_name}实验报告.tex")
        with open(tex_path, "w", encoding="utf-8") as f:
            f.write(tex_text)
            
        # Create a tiny Makefile linking to root
        makefile_content = f"""TEX = xelatex
TARGET = {lab_name}实验报告
export PATH := $(PATH):/Users/peng/Library/Python/3.9/bin
export TEXINPUTS := ..//:

all: $(TARGET).pdf

$(TARGET).pdf: $(TARGET).tex
	$(TEX) -synctex=1 -interaction=nonstopmode -file-line-error -shell-escape $(TARGET).tex
	$(TEX) -synctex=1 -interaction=nonstopmode -file-line-error -shell-escape $(TARGET).tex

clean:
	rm -f *.aux *.log *.out *.toc *.pdf *.synctex.gz
"""
        with open(os.path.join(lab_name, "Makefile"), "w", encoding="utf-8") as f:
            f.write(makefile_content)

if __name__ == "__main__":
    main()
