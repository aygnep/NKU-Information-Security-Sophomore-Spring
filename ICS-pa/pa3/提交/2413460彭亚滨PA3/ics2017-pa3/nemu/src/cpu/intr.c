#include "cpu/exec.h"
#include "memory/mmu.h"

void raise_intr(uint8_t NO, vaddr_t ret_addr) {
  /* TODO: Trigger an interrupt/exception with ``NO''.
   * That is, use ``NO'' to index the IDT.
   */
  rtl_push(&cpu.eflags.val);
  rtl_push(&cpu.cs);
  rtl_push(&ret_addr);
  //needed table's addr
  vaddr_t idt_addr = cpu.idtr.base + NO * sizeof(GateDesc);

  GateDesc gate;
  uint32_t *p = (uint32_t *)&gate;
  p[0] = vaddr_read(idt_addr, 4);
  p[1] = vaddr_read(idt_addr + 4, 4);
  
  assert(gate.present == 1);
  decoding.jmp_eip = gate.offset_15_0 | (gate.offset_31_16 << 16);
  decoding.is_jmp = true;
}

void dev_raise_intr() {
}
