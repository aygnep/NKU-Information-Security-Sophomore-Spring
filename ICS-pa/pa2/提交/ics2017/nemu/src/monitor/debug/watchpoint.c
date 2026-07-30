#include "monitor/watchpoint.h"
#include "monitor/expr.h"

#define NR_WP 32

WP* new_wp();
void free_wp(WP *wp);


static WP wp_pool[NR_WP];
static WP *head, *free_;

void init_wp_pool() {
  int i;
  for (i = 0; i < NR_WP; i ++) {
    wp_pool[i].NO = i;
    wp_pool[i].next = &wp_pool[i + 1];
  }
  wp_pool[NR_WP - 1].next = NULL;

  head = NULL;
  free_ = wp_pool;
}
/* TODO: Implement the functionality of watchpoint */
WP* new_wp(char *expr_str) {
  if (free_ == NULL) {
    printf("No free watchpoints\n");
    return NULL;
  }
  WP *wp = free_;
  free_ = free_->next;
  strcpy(wp->expr, expr_str);
  bool success = true;
  wp->old_val = expr(expr_str, &success);
  if (!success) {
    printf("Invalid expression: %s\n", expr_str);
    //guihuan
    wp->next = free_;
    free_ = wp;
    return NULL;
  }
  wp->next = head;
  head = wp;
  return wp;
}
void free_wp(WP *wp) {
  assert(wp!=NULL);
  if (head==wp) {
    head=wp->next;
  }
  else{
    WP*p=head;
    while(p!=NULL&&p->next!=wp){
      p=p->next;
    }
    assert(p!=NULL);
    p->next=wp->next;
  }

  wp->next=free_;
  free_=wp;
}
void print_wp() {
  WP *p = head;

  if (p == NULL) {
    printf("No watchpoints.\n");
    return;
  }

  printf("Num\tWhat\tValue\n");
  while (p != NULL) {
    printf("%d\t%s\t0x%x\n", p->NO, p->expr, p->old_val);
    p = p->next;
  }
}
void delete_wp(int n){
  WP *p=head;

  while(p!=NULL){
    if(p->NO==n){
      free_wp(p);
      printf("Watchpoint %d deleted.\n", n);
      return;
    }
    p=p->next;
  }
  printf("No watchpoint number %d.\n", n);
}
