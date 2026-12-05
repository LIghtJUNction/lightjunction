#ifndef LIGHTJUNCTION_PLATFORM_H
#define LIGHTJUNCTION_PLATFORM_H

#include <stdint.h>
#include <stddef.h>

#ifdef _WIN32
#include <wchar.h>
typedef wchar_t PathChar;
#define PATH_TEXT(text) L##text
#else
typedef char PathChar;
#define PATH_TEXT(text) text
#endif

typedef uint64_t Word;

char *utf8_path(const PathChar *path);
PathChar *native_path(const char *path);
PathChar *temporary_base(void);
PathChar *output_parent(const PathChar *path);
PathChar *join_path(const PathChar *parent, const PathChar *leaf);
int path_missing(const PathChar *path);
int new_temp(PathChar *pattern, int directory, Word *handle);
int write_key(const PathChar *path, const void *key, size_t size);
int set_gpg_home(const PathChar *path);
int sync_close(Word handle);
void close_file(Word handle);
int publish_file(const PathChar *staged, const PathChar *output);
void remove_file(const PathChar *path);
void remove_tree(const PathChar *path);

#endif
