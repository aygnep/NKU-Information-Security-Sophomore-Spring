#include "monitor/monitor.h"
#include "monitor/expr.h"
#include "monitor/watchpoint.h"
#include "nemu.h"

#include <stdlib.h>
#include <readline/readline.h>
#include <readline/history.h>


void cpu_exec(uint64_t);

/* We use the `readline' library to provide more flexibility to read from stdin. */
char* rl_gets() {
  static char *line_read = NULL;

  if (line_read) {
    free(line_read);
    line_read = NULL;
  }

  line_read = readline("(nemu) ");

  if (line_read && *line_read) {
    add_history(line_read);
  }

  return line_read;
}

static int cmd_help(char *args);
//c
static int cmd_c(char *args) {
  cpu_exec(-1);
  return 0;
}
//q
static int cmd_q(char *args) {
  return -1;
}
//si
static int cmd_si(char *args){
  int n=1;
  if(args!=NULL){
    sscanf(args,"%d",&n);
  }
  cpu_exec(n);
  printf("Successfully run %d instructions!\n",n);
  return 0;
};

//info todo info w
static int cmd_info(char *args){
  if(args==NULL){
    printf("Usage: info r / info w\n");
    return 0;
  }
  if(strcmp(args,"r")==0){
    printf("eax: 0x%08x\n", cpu.eax);
    printf("ecx: 0x%08x\n", cpu.ecx);
    printf("edx: 0x%08x\n", cpu.edx);
    printf("ebx: 0x%08x\n", cpu.ebx);
    printf("esp: 0x%08x\n", cpu.esp);
    printf("ebp: 0x%08x\n", cpu.ebp);
    printf("esi: 0x%08x\n", cpu.esi);
    printf("edi: 0x%08x\n", cpu.edi);
    printf("eip: 0x%08x\n", cpu.eip);
  }

  else if(strcmp(args,"w")==0){
    print_wp();
  }

  else{
    printf("Unknown info command:%s\n",args);
  }
  return 0;
}

//x todo test
static int cmd_x(char *args){
  if (args == NULL) {
    printf("Usage: x N EXPR\n");
    return 0;
  }
  
  int n;
  char *expr_str;
  sscanf(args, "%d", &n);
  expr_str = args + strcspn(args, " ") + 1;
  
  
  bool success = true;
  vaddr_t addr = expr(expr_str, &success);
  if (addr >= 128 * 1024 * 1024) {
  printf("Address 0x%08x out of bound\n", addr);
  return 0;
  }
  
  if (!success) {
    printf("Invalid expression\n");
    return 0;
  }
  
  printf("0x%08x:", addr);
  for (int i=0;i<n;i++) {
    uint32_t data=vaddr_read(addr+i*4,4);
    printf(" 0x%08x", data);
  }
  printf("\n");
  
  return 0;
}


//p todo negtive
static int cmd_p(char *args) {
  if (args == NULL) {
    printf("Usage: p EXPR\n");
    return 0;
  }
  
  bool success = true;
  uint32_t result = expr(args, &success);
  
  if (success) {
    printf("%u (0x%08x)\n", result, result);
  } else {
    printf("Invalid expression\n");
  }
  return 0;
}

//w todo test
static int cmd_w(char *args) {
  if (args == NULL) {
    printf("Usage: w EXPR\n");
    return 0;
  }
  
  WP *wp = new_wp(args);
  if (wp != NULL) {
    printf("Watchpoint %d: %s\n", wp->NO, args);
  }
  
  return 0;
}

//d todo test delete wp
static int cmd_d(char *args) {
  if (args == NULL) {
    printf("Usage: d N\n");
    return 0;
  }
  
  int n;
  sscanf(args, "%d", &n);
  
  delete_wp(n);
  return 0;
}

static struct {
  char *name;
  char *description;
  int (*handler) (char *);
} cmd_table [] = {
  { "help", "Display informations about all supported commands", cmd_help },
  { "c", "Continue the execution of the program", cmd_c },
  { "q", "Exit NEMU", cmd_q },
  {"si","Single step one instruction",cmd_si},
  {"info","Print program status",cmd_info},
  {"x","examine memory",cmd_x},
  {"p","Print expression value",cmd_p},
  {"w","Set a watchpoint",cmd_w},
  {"d","Delete watchpoint",cmd_d},
  /* TODO: Add more commands */
};

#define NR_CMD (sizeof(cmd_table) / sizeof(cmd_table[0]))

static int cmd_help(char *args) {
  /* extract the first argument */
  char *arg = strtok(NULL, " ");
  int i;

  if (arg == NULL) {
    /* no argument given */
    for (i = 0; i < NR_CMD; i ++) {
      printf("%s - %s\n", cmd_table[i].name, cmd_table[i].description);
    }
  }
  else {
    for (i = 0; i < NR_CMD; i ++) {
      if (strcmp(arg, cmd_table[i].name) == 0) {
        printf("%s - %s\n", cmd_table[i].name, cmd_table[i].description);
        return 0;
      }
    }
    printf("Unknown command '%s'\n", arg);
  }
  return 0;
}

void ui_mainloop(int is_batch_mode) {
  if (is_batch_mode) {
    cmd_c(NULL);
    return;
  }

  while (1) {
    char *str = rl_gets();
    char *str_end = str + strlen(str);

    /* extract the first token as the command */
    char *cmd = strtok(str, " ");
    if (cmd == NULL) { continue; }

    /* treat the remaining string as the arguments,
     * which may need further parsing
     */
    char *args = cmd + strlen(cmd) + 1;
    if (args >= str_end) {
      args = NULL;
    }

#ifdef HAS_IOE
    extern void sdl_clear_event_queue(void);
    sdl_clear_event_queue();
#endif

    int i;
    for (i = 0; i < NR_CMD; i ++) {
      if (strcmp(cmd, cmd_table[i].name) == 0) {
        if (cmd_table[i].handler(args) < 0) { return; }
        break;
      }
    }

    if (i == NR_CMD) { printf("Unknown command '%s'\n", cmd); }
  }
}
