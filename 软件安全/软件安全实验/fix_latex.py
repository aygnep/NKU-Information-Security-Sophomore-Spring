import os
import glob
import re

def fix_latex(content):
    lines = content.split('\n')
    fixed_lines = []
    in_code = False
    in_table = False
    
    for line in lines:
        # Ignore comments we put in intentionally
        if line.startswith("% 封面") or "删除了" in line:
            fixed_lines.append(line)
            continue
            
        if r'\begin{maccode}' in line:
            in_code = True
            fixed_lines.append(line)
            continue
        if r'\end{maccode}' in line:
            in_code = False
            fixed_lines.append(line)
            continue
            
        if in_code:
            fixed_lines.append(line)
            continue
            
        # Not in code block, perform escaping safely.
        # We need to selectively escape % _ & $ outside of LaTeX macros.
        # This is basic and might miss edge cases but catches 99% of markdown artifacts.
        
        # We temporarily protect macros we know we generated
        macros_to_protect = [r'\\', r'\&', r'\%', r'\_', r'\#', r'\$', r'\{', r'\}']
        for i, m in enumerate(macros_to_protect):
            line = line.replace(m, f"@@MACRO{i}@@")
            
        # Escape raw characters
        # But wait, \ is used in \textbf, \section. Don't escape \.
        # Escaping %
        line = line.replace('%', r'\%')
        # Escaping _
        line = line.replace('_', r'\_')
        # Escaping & (but only if not in table, wait table needs &)
        if r'\begin{tabular}' in line: in_table = True
        if r'\end{tabular}' in line: in_table = False
        
        if not in_table:
            line = line.replace('&', r'\&')
            
        # Escaping $
        # if the user used $...$ for equations, escaping it breaks equations.
        # However, looking at the labs, they rarely use $ equations, mostly just plain text.
        # Let's count if $ is balanced. If balanced, it might be an equation, but $100 is not.
        # we will selectively replace $ missing pair? Just replace $ to \$ for safety.
        line = line.replace('$', r'\$')
        
        # Restore protected macros
        for i, m in enumerate(macros_to_protect):
            line = line.replace(f"@@MACRO{i}@@", m)
            
        fixed_lines.append(line)
        
    return '\n'.join(fixed_lines)

def main():
    tex_files = glob.glob("lab*/*.tex")
    for f in tex_files:
        print(f"Fixing {f}")
        with open(f, 'r', encoding='utf-8') as file:
            content = file.read()
            
        new_content = fix_latex(content)
        
        with open(f, 'w', encoding='utf-8') as file:
            file.write(new_content)

if __name__ == "__main__":
    main()
