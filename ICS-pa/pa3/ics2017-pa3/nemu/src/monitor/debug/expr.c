#include "nemu.h"

/* We use the POSIX regex functions to process regular expressions.
 * Type 'man regex' for more information about POSIX regex functions.
 */
#include <sys/types.h>
#include <regex.h>

enum {
  TK_NOTYPE = 256, TK_EQ,//space and ==
  /* TODgit O: Add more token types */
  
  //+-*/
  TK_PLUS, TK_MINUS, TK_MUL, TK_DIV,
  TK_LP, TK_RP, //()
  
  TK_NEQ,      // !=
  
  TK_AND, TK_OR, TK_NOT,
  
  TK_NUM,  
  TK_HEX,       
  TK_REG,           
  
  // - and &
  TK_NEG, TK_DEREF
};

static struct rule {
  char *regex;
  int token_type;
} rules[] = {

  {" +", TK_NOTYPE},          // space
  {"\\+", TK_PLUS}, 
  {"-", TK_MINUS}, 
  {"\\*", TK_MUL},  
  {"/", TK_DIV},   
  {"\\(", TK_LP},    
  {"\\)", TK_RP},    
  
  {"==", TK_EQ},   
  {"!=", TK_NEQ},   
  {"&&", TK_AND}, 
  {"\\|\\|", TK_OR},   
  {"!", TK_NOT},    
  
  {"0x[0-9a-fA-F]+", TK_HEX}, //hex
  {"[0-9]+", TK_NUM},   //ordinal
  {"\\$[a-zA-Z]+", TK_REG},    // reg

  /* TODO: Add more rules.
   * Pay attention to the precedence level of different rules.
   */
};

#define NR_REGEX (sizeof(rules) / sizeof(rules[0]) )

static regex_t re[NR_REGEX];

/* Rules are used for many times.
 * Therefore we compile them only once before any usage.
 */
void init_regex() {
  int i;
  char error_msg[128];
  int ret;

  for (i = 0; i < NR_REGEX; i ++) {
    ret = regcomp(&re[i], rules[i].regex, REG_EXTENDED);
    if (ret != 0) {
      regerror(ret, &re[i], error_msg, 128);
      panic("regex compilation failed: %s\n%s", error_msg, rules[i].regex);
    }
  }
}

typedef struct token {
  int type;
  char str[32];
} Token;

Token tokens[32];
int nr_token;

static bool make_token(char *e) {
  int position = 0;
  int i;
  regmatch_t pmatch;

  nr_token = 0;

  while (e[position] != '\0') {
    /* Try all rules one by one. */
    for (i = 0; i < NR_REGEX; i ++) {
      if (regexec(&re[i], e + position, 1, &pmatch, 0) == 0 && pmatch.rm_so == 0) {
        char *substr_start = e + position;
        int substr_len = pmatch.rm_eo;

        Log("match rules[%d] = \"%s\" at position %d with len %d: %.*s",
            i, rules[i].regex, position, substr_len, substr_len, substr_start);
        position += substr_len;

        /* TODO: Now a new token is recognized with rules[i]. Add codes
         * to record the token in the array `tokens'. For certain types
         * of tokens, some extra actions should be performed.
         */
        switch (rules[i].token_type) {
          case TK_NOTYPE:
            break;
          case TK_NUM:
          case TK_REG:
          case TK_HEX:
            if (substr_len >= 32) {
              printf("Too long");
              return false;
            }
            strncpy(tokens[nr_token].str, substr_start, substr_len);
            tokens[nr_token].str[substr_len] = '\0';
            tokens[nr_token].type = rules[i].token_type;
            nr_token++;
            break;
          default:
            tokens[nr_token].type = rules[i].token_type;
            nr_token++;
            break;
        }
        if (rules[i].token_type != TK_NOTYPE) {
          int last = nr_token - 1;
          if (tokens[last].type == TK_MINUS || tokens[last].type == TK_MUL) {
            if (last == 0 || 
                (tokens[last - 1].type != TK_NUM && tokens[last - 1].type != TK_HEX && 
                 tokens[last - 1].type != TK_REG && tokens[last - 1].type != TK_RP)) {
              tokens[last].type = (tokens[last].type == TK_MINUS) ? TK_NEG : TK_DEREF;
            }
          }
        }
        break;
      }
    }
    if (i == NR_REGEX) {
      printf("no match at position %d\n%s\n%*.s^\n", position, e, position, "");
      return false;
    }
  }
  return true;
}

bool check_parentheses(int p, int q) {
  if (tokens[p].type != TK_LP || tokens[q].type != TK_RP) {
    return false;  // not P
  }
  
  int count = 0;
  for (int i = p; i <= q; i++) {
    if (tokens[i].type == TK_LP) count++;
    if (tokens[i].type == TK_RP) count--;
    
    if (count == 0 && i != q) {
      return false;
    }
  }
  
  return count == 0;
}

int find_dominant_op(int p, int q) {
  int dominant = -1;
  int dominant_prio = 999;
  int level = 0;

  for (int i = p; i <= q; i++) {
    int type = tokens[i].type;

    if (type == TK_LP) {
      level++;
      continue;
    }
    if (type == TK_RP) {
      level--;
      continue;
    }
    if (level > 0) continue;

    int prio = 0;
    switch (type) {
      case TK_OR:    prio = 1; break;
      case TK_AND:   prio = 2; break;
      case TK_EQ:
      case TK_NEQ:   prio = 3; break;
      case TK_PLUS:
      case TK_MINUS: prio = 4; break;
      case TK_MUL:
      case TK_DIV:   prio = 5; break;
      default: continue;   // 不是运算符，直接跳过
    }

    if (prio <= dominant_prio) {
      dominant_prio = prio;
      dominant = i;
    }
  }

  return dominant;
}


uint32_t eval(int p, int q) {
  if (p > q) {
    assert(0);  
    return 0;
  }
  
  if (p == q) {
    // single token
    uint32_t val;
    switch (tokens[p].type) {
      case TK_NUM:
        sscanf(tokens[p].str, "%u", &val);
        return val;
      case TK_HEX:
        sscanf(tokens[p].str, "%x", &val);
        return val;
      case TK_REG:
        if (strcmp(tokens[p].str + 1, "eax") == 0) return cpu.eax;
        if (strcmp(tokens[p].str + 1, "ecx") == 0) return cpu.ecx;
        if (strcmp(tokens[p].str + 1, "edx") == 0) return cpu.edx;
        if (strcmp(tokens[p].str + 1, "ebx") == 0) return cpu.ebx;
        if (strcmp(tokens[p].str + 1, "esp") == 0) return cpu.esp;
        if (strcmp(tokens[p].str + 1, "ebp") == 0) return cpu.ebp;
        if (strcmp(tokens[p].str + 1, "esi") == 0) return cpu.esi;
        if (strcmp(tokens[p].str + 1, "edi") == 0) return cpu.edi;
        if (strcmp(tokens[p].str + 1, "eip") == 0) return cpu.eip;
        // other reg
        printf("Unknown register: %s\n", tokens[p].str);
        assert(0);
        default:
          printf("Illegal type");
    }
  }
  
  // ()
  if (check_parentheses(p, q)) {
    return eval(p + 1, q - 1);
  }

  int op = find_dominant_op(p, q);

  if (op == -1) {
    if (tokens[p].type == TK_NEG) {
    return -eval(p + 1, q);
  }
}

  if (tokens[p].type == TK_NOT) {
    return !eval(p + 1, q);
  }

  if (tokens[p].type == TK_DEREF) {
    return vaddr_read(eval(p + 1, q), 4);
  }
  
  // digui
  assert(op >= 0);

  uint32_t val1 = eval(p, op - 1);
  uint32_t val2 = eval(op + 1, q);
  
  switch (tokens[op].type) {
    case TK_PLUS:  return val1 + val2;
    case TK_MINUS: return val1 - val2;
    case TK_MUL:   return val1 * val2;
    case TK_DIV:
      assert(val2!=0);   
      return val1 / val2;
    case TK_EQ:    return val1 == val2;
    case TK_NEQ:   return val1 != val2;
    case TK_AND:   return val1 && val2;
    case TK_OR:    return val1 || val2;
  }
  
  return 0;
}


uint32_t expr(char *e, bool *success) {
  if (!make_token(e)) {
    *success = false;
    return 0;
  }

  /* TODO: Insert codes to evaluate the expression. */
  *success = true;
  return eval(0, nr_token - 1);
}
