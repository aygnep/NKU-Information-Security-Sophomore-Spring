#include "cpu/exec.h"

/*data movement*/
make_EHelper(mov);
make_EHelper(push);
make_EHelper(pop);
make_EHelper(pusha);
make_EHelper(popa);
make_EHelper(leave);
make_EHelper(movsx);
make_EHelper(movzx);
make_EHelper(cltd);
make_EHelper(cwtl);
make_EHelper(leave);
make_EHelper(lea);

/*arithmetic*/
make_EHelper(add);
make_EHelper(sub);
make_EHelper(cmp);
make_EHelper(inc);
make_EHelper(dec);
make_EHelper(neg);
make_EHelper(adc);
make_EHelper(sbb);
make_EHelper(mul);
make_EHelper(imul1);
make_EHelper(imul2);
make_EHelper(imul3);
make_EHelper(div);
make_EHelper(idiv);
/*control*/
make_EHelper(jmp);
make_EHelper(jcc);
make_EHelper(jmp_rm);
make_EHelper(call);
make_EHelper(ret);
make_EHelper(call_rm);

/*system*/
make_EHelper(lidt);
make_EHelper(mov_r2cr);
make_EHelper(mov_cr2r);
make_EHelper(int);
make_EHelper(iret);
make_EHelper(in);
make_EHelper(out);

/*prefix and special*/
make_EHelper(operand_size);


make_EHelper(nop);

make_EHelper(inv);
make_EHelper(nemu_trap);

/*append*/
make_EHelper(xor);
make_EHelper(ret);
make_EHelper(and);
make_EHelper(or);
make_EHelper(sar);
make_EHelper(shl);
make_EHelper(test);
make_EHelper(shr);
make_EHelper(not);
make_EHelper(setcc);
make_DHelper(in_I2a);
make_DHelper(in_dx2a);
make_DHelper(out_a2I);
make_DHelper(out_a2dx);
make_EHelper(out);
make_EHelper(in);
make_EHelper(lidt);