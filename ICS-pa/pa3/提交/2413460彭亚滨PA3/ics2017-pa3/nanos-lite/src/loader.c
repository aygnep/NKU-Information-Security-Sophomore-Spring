#include "common.h"

#define DEFAULT_ENTRY ((void *)0x4000000)
#include "fs.h"

uintptr_t loader(_Protect *as, const char *filename) {
  (void)as;
  int fd=fs_open(filename, 0, 0);
  size_t size=fs_filesz(fd);
  fs_read(fd, (void *)DEFAULT_ENTRY, size);
  fs_close(fd);
  return (uintptr_t)DEFAULT_ENTRY;
}
