#include "common.h"

#define NAME(key) \
  [_KEY_##key] = #key,

static const char *keyname[256] __attribute__((used)) = {
  [_KEY_NONE] = "NONE",
  _KEYS(NAME)
};

size_t events_read(void *buf, size_t len){
  char event[32];
  int key=_read_key();
  if (key==_KEY_NONE){
    sprintf(event, "t %d\n", (int)_uptime());
  } else {
    int is_keydown = key & 0x8000;
    int keycode = key & ~0x8000;
    sprintf(event,"%s %s\n",is_keydown?"kd":"ku",keyname[keycode]);
  }
  size_t n = strlen(event);
  if(n>len)n=len;
  memcpy(buf,event,n);
  return n;
}


static char dispinfo[128] __attribute__((used));

void dispinfo_read(void *buf, off_t offset, size_t len) {
  memcpy(buf, dispinfo + offset, len);
}

void fb_write(const void *buf, off_t offset, size_t len) {
  int index = offset / 4;
  int x = index % _screen.width;
  int y = index / _screen.width;
  int pixels=len/sizeof(uint32_t);
  const uint32_t *p=(const uint32_t *)buf;
  while(pixels > 0){
    int n=_screen.width - x;
    if(n > pixels) n = pixels;
    _draw_rect(p, x, y, n, 1);
    p += n;
    pixels -= n;
    x = 0;
    y++;
  }
  _draw_sync();
}

void init_device() {
  _ioe_init();
  // TODO: print the string to array `dispinfo` with the format
  // described in the Navy-apps convention
  sprintf(dispinfo, "WIDTH:%d\nHEIGHT:%d\n", _screen.width, _screen.height);  
}
