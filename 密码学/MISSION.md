# Mission: SPN Linear Cryptanalysis

## Why
Build a usable understanding of SPN linear cryptanalysis for cryptography coursework, so the learner can explain the attack, read or write the attack code, and solve exam-style or lab-style SPN key recovery problems.

## Success looks like
- Explain why a biased linear approximation is useful for attacking an SPN cipher.
- Build and interpret a 4-bit S-box linear approximation table.
- Trace a multi-round linear characteristic through S-boxes and P-boxes.
- Understand code that guesses last-round subkey nibbles by partial decryption and bias counting.
- Solve a small SPN linear cryptanalysis exercise from formulas to recovered subkey bits.

## Constraints
- Start from zero intuition before formulas.
- Use Chinese explanations, with English terms kept when they are standard in cryptography.
- Use HTML animation where it makes bit movement or statistical bias easier to see.

## Out of scope
- Full DES linear cryptanalysis details beyond the Matsui-style idea.
- Differential cryptanalysis, except as a later comparison topic.
- Rigorous proof of every independence assumption used in piling-up.
