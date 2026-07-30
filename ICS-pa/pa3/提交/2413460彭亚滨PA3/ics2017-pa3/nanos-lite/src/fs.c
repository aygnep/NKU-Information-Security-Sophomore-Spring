#include "fs.h"
extern void ramdisk_read(void *buf, off_t offset, size_t len);
extern void ramdisk_write(const void *buf, off_t offset, size_t len);
extern void fb_write(const void *buf, off_t offset, size_t len);
extern void dispinfo_read(void *buf, off_t offset, size_t len);
extern size_t events_read(void *buf,size_t len);
typedef struct {
  char *name;
  size_t size;
  off_t disk_offset;//在ramdisk中的偏移
  off_t open_offset;//被打开之后的读写指针
} Finfo;

enum {FD_STDIN, FD_STDOUT, FD_STDERR, FD_FB, FD_EVENTS, FD_DISPINFO, FD_NORMAL};

/* This is the information about all files in disk. */
static Finfo file_table[] __attribute__((used)) = {
  {"stdin (note that this is not the actual stdin)", 0, 0},
  {"stdout (note that this is not the actual stdout)", 0, 0},
  {"stderr (note that this is not the actual stderr)", 0, 0},
  [FD_FB] = {"/dev/fb", 0, 0},
  [FD_EVENTS] = {"/dev/events", 0, 0},
  [FD_DISPINFO] = {"/proc/dispinfo", 128, 0},
#include "files.h"
};

#define NR_FILES (sizeof(file_table) / sizeof(file_table[0]))

void init_fs() {
  // TODO: initialize the size of /dev/fb
  file_table[FD_FB].size = _screen.width * _screen.height * sizeof(uint32_t);
}

int fs_open(const char *pathname, int flags,int mode) {
  for (size_t i = 0; i < NR_FILES; i++) {
    if (strcmp(pathname, file_table[i].name) == 0) {
      file_table[i].open_offset = 0;
      return i;
    }
  }
  return -1;
}

ssize_t fs_read(int fd, void *buf, size_t len) {
  switch (fd) {
    case FD_EVENTS:{
      return events_read(buf, len);
    }
    case FD_DISPINFO:{
      ssize_t remain_bytes = file_table[fd].size - file_table[fd].open_offset;
      ssize_t bytes_to_read = (len < remain_bytes) ? len : remain_bytes;
      dispinfo_read(buf, file_table[fd].open_offset, bytes_to_read);
      file_table[fd].open_offset += bytes_to_read;
      return bytes_to_read;
    }
    default:{
      ssize_t remain_bytes = file_table[fd].size - file_table[fd].open_offset;
      ssize_t bytes_to_read = (len < remain_bytes) ? len : remain_bytes;
      ramdisk_read(buf, file_table[fd].disk_offset + file_table[fd].open_offset, bytes_to_read);
      file_table[fd].open_offset += bytes_to_read;
      return bytes_to_read;
    }
  }
}

ssize_t fs_write(int fd, const void *buf, size_t len) {
  switch (fd) {
    case FD_STDOUT:
    case FD_STDERR:{
      for (size_t i = 0; i < len; i++) {
        _putc(((char *)buf)[i]);
      }
      return len;
    }
    case FD_FB:{
      ssize_t offset = file_table[fd].disk_offset + file_table[fd].open_offset;
      ssize_t bytes_to_write = (len < file_table[fd].size - file_table[fd].open_offset) ? len : (file_table[fd].size - file_table[fd].open_offset);
      fb_write(buf, offset, bytes_to_write);
      file_table[fd].open_offset += bytes_to_write;
      return bytes_to_write;
    }
    default:{
      ssize_t remain_bytes = file_table[fd].size - file_table[fd].open_offset;
      ssize_t bytes_to_write = (len < remain_bytes) ? len : remain_bytes;
      ramdisk_write(buf, file_table[fd].disk_offset + file_table[fd].open_offset, bytes_to_write);
      file_table[fd].open_offset += bytes_to_write;
      return bytes_to_write;
    }
  }
}

int fs_close(int fd) {
  file_table[fd].open_offset = 0;
  return 0;
}

off_t fs_lseek(int fd, off_t offset, int whence) {
  off_t new_offset;
  switch (whence) {
    case SEEK_SET://begin from head
      new_offset = offset;
      break;

    case SEEK_CUR://current
      new_offset = file_table[fd].open_offset + offset;
      break;

    case SEEK_END://end
      new_offset = file_table[fd].size + offset;
      break;

    default:
      return -1; // Invalid 'whence'
  }
  if (new_offset < 0 || new_offset > file_table[fd].size) {
    return -1; // Invalid offset
  }
  file_table[fd].open_offset = new_offset;
  return new_offset;
}

size_t fs_filesz(int fd) {
  return file_table[fd].size;
}